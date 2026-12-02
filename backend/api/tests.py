from django.contrib.auth import get_user_model
from django.test import TestCase


class AdminTests(TestCase):
    def test_admin_uses_storepilot_theme(self):
        self.client.force_login(get_user_model().objects.create_superuser(username='t', email='t@example.com'))
        response = self.client.get('/admin/')
        self.assertContains(response, 'StorePilot')
        self.assertContains(response, 'cyborg')
