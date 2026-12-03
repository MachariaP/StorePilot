import time
from io import StringIO

from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings

from .admin_security import accept, totp
from .models import SecondFactor, User

PASSWORD = 'Strong-pass-481'


def now_code(factor):
    return totp(factor.secret, int(time.time() // 30))


class TotpTests(TestCase):
    def test_matches_the_published_example_and_works_once(self):
        secret = 'GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ'  # RFC 6238's test key
        self.assertEqual(totp(secret, 59 // 30), '287082')
        factor = SecondFactor.objects.create(user=User.objects.create_user(username='a', email='a@a.com'), secret=secret)
        self.assertFalse(accept(factor, '000000', now=59))
        self.assertFalse(accept(factor, 'abc', now=59))
        self.assertTrue(accept(factor, '287082', now=59))
        self.assertFalse(accept(factor, '287082', now=59))


class AdminLoginTests(TestCase):
    def setUp(self):
        cache.clear()
        self.boss = User.objects.create_superuser(username='boss', email='boss@a.com', password=PASSWORD)

    def sign_in(self, password=PASSWORD):
        return self.client.post('/admin/login/?next=/admin/', {'username': 'boss@a.com', 'password': password,
                                                              'next': '/admin/'})

    def enrol(self):
        call_command('admin_2fa', 'boss@a.com', stdout=StringIO())
        return SecondFactor.objects.get()

    def test_attempts_are_limited(self):
        for _ in range(10):
            self.assertEqual(self.sign_in('wrong').status_code, 200)
        self.assertEqual(self.sign_in().status_code, 429)

    def test_an_account_with_an_app_needs_its_code(self):
        factor = self.enrol()
        self.sign_in()
        sent = self.client.get('/admin/', follow=True)
        self.assertEqual(sent.request['PATH_INFO'], '/admin/second-factor/')
        self.assertEqual(self.client.get('/admin/userauths/user/').status_code, 302)
        wrong = self.client.post('/admin/second-factor/', {'code': 'nope', 'next': '/admin/'})
        self.assertIn('not right', wrong.content.decode())
        done = self.client.post('/admin/second-factor/', {'code': now_code(factor), 'next': 'https://evil.test/'})
        self.assertEqual(done['Location'], '/admin/')
        self.assertEqual(self.client.get('/admin/userauths/user/').status_code, 200)

    def test_codes_cannot_be_guessed_without_end(self):
        self.enrol()
        self.client.force_login(self.boss)
        for _ in range(10):
            self.client.post('/admin/second-factor/', {'code': 'nope'})
        self.assertEqual(self.client.post('/admin/second-factor/', {'code': 'nope'}).status_code, 429)

    @override_settings(ADMIN_2FA_REQUIRED=True)
    def test_when_required_an_account_without_an_app_stays_out_and_can_log_out(self):
        self.client.force_login(self.boss)
        self.assertEqual(self.client.get('/admin/userauths/user/').status_code, 302)
        self.assertIn('admin_2fa boss@a.com', self.client.get('/admin/second-factor/').content.decode())
        self.client.post('/admin/second-factor/', {'logout': ''})
        self.assertNotIn('_auth_user_id', self.client.session)
