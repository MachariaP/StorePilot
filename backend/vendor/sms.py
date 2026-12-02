"""Text messages through Africa's Talking. Without keys, a development server prints them instead."""
import logging

import requests
from django.conf import settings
from rest_framework.exceptions import APIException

logger = logging.getLogger(__name__)


class SmsError(APIException):
    status_code = 503
    default_detail = 'We could not send the text message. Try again later.'


def send_sms(phone, message):
    """phone is 2547XXXXXXXX or 2541XXXXXXXX."""
    if not (settings.SMS_USERNAME and settings.SMS_API_KEY):
        if settings.DEBUG:
            logger.warning('SMS not set up. To +%s: %s', phone, message)
            return
        logger.error('SMS_USERNAME and SMS_API_KEY are not set.')
        raise SmsError('Text messages are not set up yet.')
    body = {'username': settings.SMS_USERNAME, 'to': f'+{phone}', 'message': message}
    if settings.SMS_SENDER_ID:
        body['from'] = settings.SMS_SENDER_ID
    try:
        response = requests.post(settings.SMS_URL, data=body, timeout=15,
                                 headers={'apiKey': settings.SMS_API_KEY, 'Accept': 'application/json'})
        response.raise_for_status()
        recipient = response.json()['SMSMessageData']['Recipients'][0]
        accepted = recipient['statusCode'] in (100, 101, 102)  # processed, sent, queued
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError):
        logger.exception('SMS request failed')
        raise SmsError()
    if not accepted:
        logger.error('SMS refused with status %s', recipient.get('status'))
        raise SmsError()
