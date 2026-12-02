"""Prove that the configured outside services accept our settings. Never prints keys."""
import requests
import stripe
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.mail import send_mail
from django.core.management.base import BaseCommand, CommandError


def check_stripe():
    if not settings.STRIPE_SECRET_KEY:
        return None
    stripe.Balance.retrieve(api_key=settings.STRIPE_SECRET_KEY)
    return 'test mode' if settings.STRIPE_SECRET_KEY.startswith(('sk_test_', 'rk_test_')) else 'LIVE KEY: real money'


def check_mpesa():
    keys = (settings.MPESA_CONSUMER_KEY, settings.MPESA_CONSUMER_SECRET)
    if not all((*keys, settings.MPESA_SHORTCODE, settings.MPESA_PASSKEY, settings.MPESA_CALLBACK_URL)):
        return None
    requests.get(f'{settings.MPESA_BASE_URL}/oauth/v1/generate?grant_type=client_credentials',
                 auth=keys, timeout=15).raise_for_status()
    return 'sandbox' if 'sandbox' in settings.MPESA_BASE_URL else 'LIVE: real money'


def check_storage():
    if 'S3' not in settings.STORAGES['default']['BACKEND']:
        return None
    name = default_storage.save('service-check.txt', ContentFile(b'ok'))
    default_storage.delete(name)
    return 'can write and delete'


class Command(BaseCommand):
    help = 'Check Stripe, M-Pesa, file storage and (with --email) email.'

    def add_arguments(self, parser):
        parser.add_argument('--email', help='Send a test message to this address')

    def handle(self, *args, email=None, **options):
        checks = [('Stripe', check_stripe), ('M-Pesa', check_mpesa), ('S3 storage', check_storage)]
        if email:
            checks.append(('Email', lambda: self.send(email)))
        failed = []
        for name, check in checks:
            try:
                result = check()
            except Exception as error:  # report every service, whatever one of them raises
                failed.append(name)
                self.stdout.write(f'{name}: FAILED ({type(error).__name__})')
                continue
            self.stdout.write(f'{name}: ' + (f'OK, {result}' if result else 'not set up'))
        if failed:
            raise CommandError('Failed: ' + ', '.join(failed))

    def send(self, address):
        send_mail('StorePilot test message', 'Email from StorePilot works.', None, [address])
        console = 'console' in settings.EMAIL_BACKEND
        return 'printed here only; set the SMTP settings to send for real' if console else f'sent to {address}'
