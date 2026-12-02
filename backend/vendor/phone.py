"""One-time codes that prove someone holds a phone number before they open a shop."""
import secrets
from datetime import timedelta

from django.contrib.auth.hashers import check_password, make_password
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from rest_framework.exceptions import Throttled, ValidationError

from .models import PhoneCode
from .sms import send_sms

LIFETIME = timedelta(minutes=10)
GAP = timedelta(minutes=1)
DAILY_SENDS = 5  # each message costs money, and strangers' phones must not be flooded
TRIES = 5


@transaction.atomic  # a message that fails to send is not counted
def send_code(phone):
    now = timezone.now()
    row = PhoneCode.objects.select_for_update().filter(phone=phone).first() or PhoneCode(phone=phone)
    if row.window_start is None or now - row.window_start > timedelta(days=1):
        row.window_start, row.sends = now, 0
    elif now - row.sent < GAP:
        raise Throttled(detail='A code was just sent. Wait a minute before asking again.')
    if row.sends >= DAILY_SENDS:
        raise Throttled(detail='Too many codes for this number today. Try again tomorrow.')
    code = f'{secrets.randbelow(10 ** 6):06}'
    row.code, row.sent, row.tries = make_password(code), now, 0
    row.sends += 1
    row.save()
    send_sms(phone, f'Your StorePilot seller code is {code}. It lasts 10 minutes. Do not share it.')


def check_code(phone, code):
    """Counts the try. Call outside a transaction, so a wrong guess stays counted."""
    row = PhoneCode.objects.filter(phone=phone, sent__gt=timezone.now() - LIFETIME).first()
    if not row or not PhoneCode.objects.filter(pk=row.pk, tries__lt=TRIES).update(tries=F('tries') + 1):
        raise ValidationError({'code': ['This code has expired. Ask for a new one.']})
    if not check_password(code, row.code):
        raise ValidationError({'code': ['That code is not right.']})
    return row


def use_code(row):
    """A code opens one shop. The row stays, so the daily limit still counts."""
    if not PhoneCode.objects.filter(pk=row.pk, code=row.code).update(code=''):
        raise ValidationError({'code': ['This code has already been used.']})
