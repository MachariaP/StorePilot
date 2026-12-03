import base64
import secrets

from django.core.management.base import BaseCommand, CommandError

from userauths.models import SecondFactor, User


class Command(BaseCommand):
    help = 'Give a staff account an authenticator app key (replacing any old one); --remove takes it away.'

    def add_arguments(self, parser):
        parser.add_argument('email')
        parser.add_argument('--remove', action='store_true')

    def handle(self, *args, email, remove=False, **options):
        user = User.objects.filter(email__iexact=email, is_staff=True).first()
        if not user:
            raise CommandError('No staff account has that email.')
        SecondFactor.objects.filter(user=user).delete()
        if remove:
            self.stdout.write('Removed.')
            return
        secret = base64.b32encode(secrets.token_bytes(20)).decode()
        SecondFactor.objects.create(user=user, secret=secret)
        self.stdout.write('Add this key to an authenticator app (time based). It is shown only now; keep it private.')
        self.stdout.write(f'Key:  {secret}')
        self.stdout.write(f'Link: otpauth://totp/StorePilot:{user.email}?secret={secret}&issuer=StorePilot')
