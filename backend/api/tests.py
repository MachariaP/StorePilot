import json
import logging
import os
import subprocess
import sys
from io import StringIO
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.management import CommandError, call_command
from django.db import DatabaseError
from django.test import SimpleTestCase, TestCase
from storages.backends.s3 import S3Storage

from store.models import Product
from vendor.models import Vendor


def load_settings(**env):
    """Read the settings afresh in a clean process with only these variables set."""
    code = ('import json, backend.settings as s; print(json.dumps({"debug": s.DEBUG, '
            '"hosts": s.ALLOWED_HOSTS, "storage": s.STORAGES["default"]["BACKEND"], "options": s.STORAGES["default"].get("OPTIONS", {}), '
            '"db": s.DATABASES["default"]["ENGINE"], "docs": getattr(s, "API_DOCS", None), "cache": getattr(s, "CACHES", {}).get("default", {}).get("BACKEND", "memory")}))')
    clean = {'PATH': os.environ['PATH'], 'PYTHON_DOTENV_DISABLED': '1', **env}
    done = subprocess.run([sys.executable, '-c', code], cwd=settings.BASE_DIR, env=clean, capture_output=True, text=True)
    if done.returncode:
        raise AssertionError(done.stderr.strip().splitlines()[-1])
    return json.loads(done.stdout)


class AdminTests(TestCase):
    def test_admin_uses_storepilot_theme(self):
        self.client.force_login(get_user_model().objects.create_superuser(username='t', email='t@example.com'))
        response = self.client.get('/admin/')
        self.assertContains(response, 'StorePilot')
        self.assertContains(response, 'cyborg')


class LoginTests(TestCase):
    def setUp(self):
        cache.clear()  # rate-limit counters

    def test_login_and_refresh_rotation(self):
        password = 'a-long-test-passphrase'
        get_user_model().objects.create_user(username='lee', email='lee@a.com', password=password)
        bad = self.client.post('/api/v1/user/token/', {'email': 'lee@a.com', 'password': 'wrong'})
        self.assertEqual(bad.status_code, 401)
        login = self.client.post('/api/v1/user/token/', {'email': 'lee@a.com', 'password': password})
        self.assertEqual(login.status_code, 200)
        self.assertNotIn('access', login.json())
        self.assertNotIn('refresh', login.json())

        old_refresh = login.cookies['refresh_token'].value
        renewed = self.client.post('/api/v1/user/token/refresh/')
        self.assertEqual(renewed.status_code, 200)
        self.assertNotEqual(renewed.cookies['refresh_token'].value, old_refresh)

        # Rotation blacklists the old refresh token.
        self.client.cookies['refresh_token'] = old_refresh
        self.assertEqual(self.client.post('/api/v1/user/token/refresh/').status_code, 401)


class RegisterApiTests(TestCase):
    def setUp(self):
        cache.clear()  # rate-limit counters

    def test_register_then_log_in(self):
        password = 'a-long-test-passphrase'
        data = {'full_name': 'Rae', 'email': 'rae@a.com', 'phone': '0700',
                'password': password, 'password2': password}
        self.assertEqual(self.client.post('/api/v1/user/register/', data).status_code, 201)
        self.assertEqual(self.client.post('/api/v1/user/register/', data).status_code, 400)  # same email
        login = self.client.post('/api/v1/user/token/', {'email': 'rae@a.com', 'password': password})
        self.assertEqual(login.status_code, 200)


class ApiDocsTests(TestCase):
    def test_docs_load_and_list_endpoints(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        with self.assertNoLogs('drf_yasg', level='WARNING'):  # every view can be described
            schema = self.client.get('/?format=openapi').json()
        # swagger lists paths relative to the shared prefix
        paths = {schema['basePath'].rstrip('/') + path for path in schema['paths']}
        self.assertLessEqual({'/api/v1/user/register/', '/api/v1/user/token/'}, paths)


class CorsTests(TestCase):
    def test_only_the_frontend_origin_is_allowed(self):
        def allowed(origin):
            response = self.client.options('/api/v1/user/token/', HTTP_ORIGIN=origin,
                                           HTTP_ACCESS_CONTROL_REQUEST_METHOD='POST')
            return response.headers.get('access-control-allow-origin')

        self.assertEqual(allowed('http://localhost:5173'), 'http://localhost:5173')
        self.assertIsNone(allowed('https://evil.example'))


class PasswordResetRequestTests(TestCase):
    url = '/api/v1/user/password-reset/'

    def setUp(self):
        cache.clear()  # rate-limit counters

    def test_sends_a_link_without_revealing_accounts(self):
        get_user_model().objects.create_user(username='pat', email='pat@a.com', password='a-long-test-passphrase')
        known = self.client.post(self.url, {'email': 'pat@a.com'})
        unknown = self.client.post(self.url, {'email': 'nobody@a.com'})
        self.assertEqual((known.status_code, known.json()), (unknown.status_code, unknown.json()))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('/create-new-password?uidb64=', mail.outbox[0].body)

    def test_requests_are_rate_limited(self):
        codes = [self.client.post(self.url, {'email': 'x@a.com'}).status_code for _ in range(6)]
        self.assertEqual(codes[-1], 429)


class PasswordChangeTests(TestCase):
    old, new = 'a-long-test-passphrase', 'another-long-passphrase'

    def setUp(self):
        cache.clear()
        get_user_model().objects.create_user(username='ray', email='ray@a.com', password=self.old)

    def post(self, path, data):
        return self.client.post(f'/api/v1/user/{path}/', data)

    def test_link_changes_the_password_once_and_ends_sessions(self):
        login = self.post('token', {'email': 'ray@a.com', 'password': self.old})
        refresh = login.cookies['refresh_token'].value
        self.post('password-reset', {'email': 'ray@a.com'})
        link = next(word for word in mail.outbox[0].body.split() if word.startswith('http'))
        data = {key: value[0] for key, value in parse_qs(urlsplit(link).query).items()}

        self.assertEqual(self.post('password-change', {**data, 'password': '123'}).status_code, 400)
        self.assertEqual(self.post('password-change', {**data, 'token': 'wrong', 'password': self.new}).status_code, 400)
        self.assertEqual(self.post('password-change', {**data, 'password': self.new}).status_code, 200)
        self.assertEqual(self.post('password-change', {**data, 'password': self.old}).status_code, 400)
        self.client.cookies['refresh_token'] = refresh
        self.assertEqual(self.post('token/refresh', {}).status_code, 401)
        self.assertEqual(self.post('token', {'email': 'ray@a.com', 'password': self.new}).status_code, 200)


class StorageSettingsTests(SimpleTestCase):
    def test_uploads_go_to_s3_only_when_a_bucket_is_named(self):
        self.assertIn('FileSystemStorage', load_settings()['storage'])
        self.assertIn('S3Storage', load_settings(AWS_STORAGE_BUCKET_NAME='b')['storage'])
        r2 = {'AWS_STORAGE_BUCKET_NAME': 'b', 'AWS_S3_ENDPOINT_URL': 'https://id.r2.cloudflarestorage.com'}
        with self.assertRaisesMessage(AssertionError, 'AWS_S3_CUSTOM_DOMAIN'):  # pictures would have no public address
            load_settings(**r2)
        options = load_settings(**r2, AWS_S3_CUSTOM_DOMAIN='media.a.test')['options']
        self.assertEqual((options['endpoint_url'], options['region_name']), (r2['AWS_S3_ENDPOINT_URL'], 'auto'))
        self.assertEqual(S3Storage(**options).url('products/x.jpg'), 'https://media.a.test/products/x.jpg')


class HostedSettingsTests(SimpleTestCase):
    def test_local_work_stays_in_debug_and_hosting_turns_it_off(self):
        self.assertEqual((load_settings()['debug'], load_settings()['docs']), (True, True))
        hosted = load_settings(DJANGO_ALLOWED_HOSTS='a.test, b.test', DJANGO_SECRET_KEY='x' * 50)
        self.assertEqual((hosted['debug'], hosted['docs'], hosted['hosts']), (False, False, ['a.test', 'b.test']))

    def test_hosting_without_a_secret_key_is_refused(self):
        with self.assertRaisesMessage(AssertionError, 'DJANGO_SECRET_KEY'):
            load_settings(RAILWAY_PUBLIC_DOMAIN='x.up.railway.app')


class DatabaseSettingsTests(SimpleTestCase):
    def test_uses_postgres_only_when_given_an_address(self):
        self.assertIn('sqlite', load_settings()['db'])
        hosted = load_settings(DATABASE_URL='postgresql://u:p@db.test/n', DJANGO_SECRET_KEY='x' * 50)
        self.assertEqual((hosted['db'], hosted['debug']), ('django.db.backends.postgresql', False))


class LoginLimitTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_guessing_is_slowed_down(self):
        codes = [self.client.post('/api/v1/user/token/', {'email': 'x@a.com', 'password': 'no'}).status_code
                 for _ in range(11)]
        self.assertEqual((codes[0], codes[-1]), (401, 429))

    def test_registrations_are_limited(self):
        codes = [self.client.post('/api/v1/user/register/', {}).status_code for _ in range(11)]
        self.assertEqual((codes[0], codes[-1]), (400, 429))


class LogoutTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_a_logged_out_session_cannot_be_renewed(self):
        get_user_model().objects.create_user(username='lo', email='lo@a.com', password='a-long-test-passphrase')
        login = self.client.post(
            '/api/v1/user/token/',
            {'email': 'lo@a.com', 'password': 'a-long-test-passphrase'},
        )
        refresh = login.cookies['refresh_token'].value

        logout = self.client.post('/api/v1/user/logout/')
        self.assertEqual(logout.status_code, 200)
        self.assertEqual(logout.cookies['access_token']['max-age'], 0)
        self.assertEqual(logout.cookies['refresh_token']['max-age'], 0)

        # Even if a client tries to restore the old cookie, it is blacklisted.
        self.client.cookies['refresh_token'] = refresh
        self.assertEqual(self.client.post('/api/v1/user/token/refresh/').status_code, 401)


class PasswordUpdateTests(TestCase):
    old, new = 'a-long-test-passphrase', 'another-long-passphrase'

    def setUp(self):
        cache.clear()
        get_user_model().objects.create_user(username='up', email='up@a.com', password=self.old)

    def test_needs_the_old_password_and_ends_other_sessions(self):
        login = self.client.post(
            '/api/v1/user/token/',
            {'email': 'up@a.com', 'password': self.old},
        )
        self.assertEqual(login.status_code, 200)
        old_refresh = login.cookies['refresh_token'].value

        def change(**data):
            return self.client.post(
                '/api/v1/user/password/',
                {'old_password': self.old, 'new_password': self.new, **data},
            )

        self.assertEqual(change(old_password='wrong').status_code, 400)
        self.assertEqual(change(new_password='123').status_code, 400)

        changed = change()
        self.assertEqual(changed.status_code, 200)
        self.assertEqual(changed.cookies['access_token']['max-age'], 0)
        self.assertEqual(changed.cookies['refresh_token']['max-age'], 0)

        # Changing the password ends every old session.
        self.client.cookies['refresh_token'] = old_refresh
        self.assertEqual(
            self.client.post('/api/v1/user/token/refresh/').status_code,
            401,
        )

        self.assertEqual(
            self.client.post(
                '/api/v1/user/token/',
                {'email': 'up@a.com', 'password': self.old},
            ).status_code,
            401,
        )
        self.assertEqual(
            self.client.post(
                '/api/v1/user/token/',
                {'email': 'up@a.com', 'password': self.new},
            ).status_code,
            200,
        )


class ContactTests(TestCase):
    def setUp(self):
        cache.clear()

    def send(self, **data):
        return self.client.post('/api/v1/contact/', {'name': 'Ann', 'email': 'ann@a.com', 'message': 'Hi', **data})

    def test_reaches_only_the_owner_when_set_up(self):
        self.assertEqual(self.send().status_code, 503)
        with self.settings(CONTACT_EMAIL='owner@a.com'):
            self.assertEqual(self.send(to='victim@a.com').status_code, 200)
            self.assertEqual(self.send(email='nonsense').status_code, 400)
        self.assertEqual([(m.to, m.reply_to) for m in mail.outbox], [(['owner@a.com'], ['ann@a.com'])])


class SitemapTests(TestCase):
    def test_lists_only_what_the_public_can_see(self):
        owner = get_user_model().objects.create_user(username='s', email='s@a.com')
        shop = Vendor.objects.create(user=owner, name='Shop', active=True)
        Product.objects.create(title='Seen', vendor=shop, status='published')
        Product.objects.create(title='Hidden', vendor=shop, status='draft')
        with self.settings(FRONTEND_URL='https://shop.test'):
            text = self.client.get('/api/v1/sitemap.xml').content.decode()
        self.assertIn('<loc>https://shop.test/detail/seen</loc>', text)
        self.assertIn('/shop/shop', text)
        self.assertNotIn('hidden', text)


class HealthTests(TestCase):
    def test_reports_whether_the_database_answers(self):
        self.assertEqual(self.client.get('/api/v1/health/').json(), {'status': 'ok'})
        with patch('api.views.connection.cursor', side_effect=DatabaseError('down')), self.assertLogs('api.views'):
            response = self.client.get('/api/v1/health/')
        self.assertEqual(response.status_code, 503)
        self.assertNotIn('down', response.content.decode())


class ErrorEmailTests(TestCase):
    def test_serious_errors_reach_the_owner(self):
        with self.settings(ADMINS=[('Owner', 'owner@a.com')], DEBUG=False):
            logging.getLogger('store.payments').error('Order x is oversold')
        self.assertEqual(mail.outbox[0].to, ['owner@a.com'])


class SharedCacheTests(SimpleTestCase):
    def test_hosted_rate_limits_are_shared_between_processes(self):
        self.assertEqual(load_settings()['cache'], 'memory')
        hosted = load_settings(DJANGO_ALLOWED_HOSTS='a.test', DJANGO_SECRET_KEY='x' * 50)
        self.assertIn('DatabaseCache', hosted['cache'])


class CheckServicesTests(TestCase):
    def run_check(self, **options):
        out = StringIO()
        call_command('check_services', stdout=out, **options)
        return out.getvalue()

    def test_reports_missing_services_and_sends_a_test_email(self):
        text = self.run_check(email='me@a.com')
        for line in ('Stripe: not set up', 'M-Pesa: not set up', 'S3 storage: not set up', 'Email: OK'):
            self.assertIn(line, text)
        self.assertEqual(mail.outbox[0].to, ['me@a.com'])

    def test_a_refused_key_fails_without_showing_it(self):
        out = StringIO()
        with self.settings(STRIPE_SECRET_KEY='sk_test_hidden'), \
                patch('stripe.Balance.retrieve', side_effect=RuntimeError('sk_test_hidden')), \
                self.assertRaises(CommandError):
            call_command('check_services', stdout=out)
        self.assertIn('Stripe: FAILED (RuntimeError)', out.getvalue())
        self.assertNotIn('hidden', out.getvalue())
