from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode


def send_password_reset(user):
    query = urlencode({
        'uidb64': urlsafe_base64_encode(force_bytes(user.pk)),
        'token': default_token_generator.make_token(user),
    })
    link = f'{settings.FRONTEND_URL}/create-new-password?{query}'
    send_mail(
        'Reset your StorePilot password',
        f'Open this link within one hour to choose a new password:\n\n{link}\n\n'
        'If you did not ask for this, ignore this message.',
        None,
        [user.email],
    )
