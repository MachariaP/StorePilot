"""M-Pesa "STK push" (Safaricom Daraja): a payment prompt on the buyer's phone.

Safaricom's callbacks are not signed, so their contents are not believed: they only prompt a check.
An order is only marked paid after asking Safaricom about the request ID stored on it.
"""
import base64
import logging
import math
from datetime import datetime, timedelta, timezone

import requests
from django.conf import settings

from .errors import PaymentError, PaymentsOff

logger = logging.getLogger(__name__)
EAT = timezone(timedelta(hours=3))
# Anything not listed here or '0' is treated as still undecided, never as failed
FAILED = {'1', '1001', '1019', '1025', '1032', '1037', '2001', '9999'}


def _post(path, body):
    keys = (settings.MPESA_CONSUMER_KEY, settings.MPESA_CONSUMER_SECRET)
    if not all((*keys, settings.MPESA_SHORTCODE, settings.MPESA_PASSKEY, settings.MPESA_CALLBACK_URL)):
        raise PaymentsOff('M-Pesa payments are not set up yet.')
    stamp = datetime.now(EAT).strftime('%Y%m%d%H%M%S')
    password = base64.b64encode(f'{settings.MPESA_SHORTCODE}{settings.MPESA_PASSKEY}{stamp}'.encode()).decode()
    try:
        token = requests.get(f'{settings.MPESA_BASE_URL}/oauth/v1/generate?grant_type=client_credentials',
                             auth=keys, timeout=15)
        token.raise_for_status()
        response = requests.post(
            f'{settings.MPESA_BASE_URL}{path}', timeout=30,
            headers={'Authorization': f'Bearer {token.json()["access_token"]}'},
            json={'BusinessShortCode': settings.MPESA_SHORTCODE, 'Password': password, 'Timestamp': stamp, **body})
        return response.ok, response.json()
    except (requests.RequestException, ValueError, KeyError):
        logger.exception('M-Pesa request failed')
        raise PaymentError()


def send_prompt(order, phone):
    """Ask the phone to pay the order total, rounded up to whole shillings. Returns the request ID."""
    ok, data = _post('/mpesa/stkpush/v1/processrequest', {
        # shortcut: PayBill only; a Till needs CustomerBuyGoodsOnline and its own PartyB
        'TransactionType': 'CustomerPayBillOnline',
        'Amount': math.ceil(order.total),
        'PartyA': phone, 'PartyB': settings.MPESA_SHORTCODE, 'PhoneNumber': phone,
        'CallBackURL': settings.MPESA_CALLBACK_URL,
        'AccountReference': order.oid[:12],
        'TransactionDesc': 'Order payment',
    })
    if not ok or data.get('ResponseCode') != '0':
        logger.error('M-Pesa refused the prompt: %s', data)
        raise PaymentError('M-Pesa did not accept the request. Check the number and try again.')
    return data['CheckoutRequestID']


def query(request_id):
    """'paid', 'failed' or 'pending'."""
    ok, data = _post('/mpesa/stkpushquery/v1/query', {'CheckoutRequestID': request_id})
    if ok:
        code = str(data.get('ResultCode'))
        return 'paid' if code == '0' else 'failed' if code in FAILED else 'pending'
    if 'being processed' in data.get('errorMessage', ''):
        return 'pending'
    logger.error('M-Pesa query failed: %s', data)
    raise PaymentError()
