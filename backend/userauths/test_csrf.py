
from django.test import TestCase
from rest_framework.test import APIClient


class CSRFTokenTests(TestCase):
    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=True)

    def test_csrf_endpoint_returns_token_and_sets_cookie(self):
        response = self.client.get('/api/v1/user/csrf/')

        self.assertEqual(response.status_code, 200)
        self.assertIn('csrfToken', response.data)
        self.assertTrue(response.data['csrfToken'])
        self.assertIn('csrftoken', response.cookies)

    def test_csrf_endpoint_is_available_without_authentication(self):
        response = self.client.get('/api/v1/user/csrf/')

        self.assertEqual(response.status_code, 200)

