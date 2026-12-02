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
