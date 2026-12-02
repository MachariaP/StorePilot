from django.contrib.auth import get_user_model
from django.test import TestCase


class AdminTests(TestCase):
    def test_admin_uses_storepilot_theme(self):
        self.client.force_login(get_user_model().objects.create_superuser(username='t', email='t@example.com'))
        response = self.client.get('/admin/')
        self.assertContains(response, 'StorePilot')
        self.assertContains(response, 'cyborg')


class LoginTests(TestCase):
    def test_login_and_refresh_rotation(self):
        password = 'a-long-test-passphrase'
        get_user_model().objects.create_user(username='lee', email='lee@a.com', password=password)
        bad = self.client.post('/api/v1/user/token/', {'email': 'lee@a.com', 'password': 'wrong'})
        self.assertEqual(bad.status_code, 401)
        tokens = self.client.post('/api/v1/user/token/', {'email': 'lee@a.com', 'password': password}).json()
        refresh = {'refresh': tokens['refresh']}
        self.assertEqual(self.client.post('/api/v1/user/token/refresh/', refresh).status_code, 200)
        # a used refresh token must not work twice
        self.assertEqual(self.client.post('/api/v1/user/token/refresh/', refresh).status_code, 401)


class RegisterApiTests(TestCase):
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
