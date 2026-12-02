import tempfile
from io import StringIO

from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings
from rest_framework_simplejwt.tokens import RefreshToken

from userauths.models import User

from .models import CartOrder, Product


@override_settings(DEBUG=True, MEDIA_ROOT=tempfile.mkdtemp())
class SeedDemoTests(TestCase):
    def seed(self):
        call_command('seed_demo', stdout=StringIO())

    def test_fills_the_superusers_dashboards_once(self):
        admin = User.objects.create_superuser(username='boss', email='boss@a.com', password='pass-for-tests-1')
        self.seed()
        counts = (Product.objects.count(), CartOrder.objects.count())
        self.seed()
        self.assertEqual((Product.objects.count(), CartOrder.objects.count()), counts)
        auth = {'HTTP_AUTHORIZATION': f'Bearer {RefreshToken.for_user(admin).access_token}'}

        def get(url):
            return self.client.get(f'/api/v1/{url}', **auth).json()

        self.assertGreater(float(get('vendor/stats/')['revenue']), 0)
        self.assertGreater(len(get('vendor/charts/')['orders']), 2)  # spread over months
        self.assertEqual(len(get('customer/orders/')), 2)
        self.assertTrue(get('customer/wishlist/') and get('customer/notifications/'))
        for order in CartOrder.objects.all():
            self.assertEqual(order.total, sum(item.total for item in order.items.all()))
            self.assertEqual(order.total, order.initial_total - order.saved)
        admin.refresh_from_db()
        self.assertTrue(admin.check_password('pass-for-tests-1'))

    def test_refuses_without_a_superuser_or_outside_development(self):
        with self.assertRaises(CommandError):
            self.seed()
        User.objects.create_superuser(username='boss', email='boss@a.com')
        with override_settings(DEBUG=False), self.assertRaises(CommandError):
            self.seed()
