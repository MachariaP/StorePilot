"""Card payments through Stripe's hosted checkout page. The amount always comes from the order."""
import logging

import stripe
from django.conf import settings
from django.db import transaction
from rest_framework.exceptions import APIException, ValidationError

from .models import CartOrder
from .notifications import notify_paid

CURRENCY = 'kes'  # the shop's currency
logger = logging.getLogger(__name__)


class PaymentError(APIException):
    status_code = 502
    default_detail = 'The payment service could not be reached. Try again shortly.'


class PaymentsOff(APIException):
    status_code = 503
    default_detail = 'Card payments are not set up yet.'


def _stripe(method, *args, **kwargs):
    if not settings.STRIPE_SECRET_KEY:
        raise PaymentsOff()
    try:
        return method(*args, api_key=settings.STRIPE_SECRET_KEY, **kwargs)
    except stripe.StripeError:
        logger.exception('Stripe request failed')  # details stay on the server
        raise PaymentError()


def _success_url(order, session_id):
    # Not urlencoded: Stripe only fills in its placeholder when the braces stay as they are
    return f'{settings.FRONTEND_URL}/payment-success/{order.oid}?session_id={session_id}'


def close_session(order):
    """Call before an order changes: its old payment page must not be able to pay the old amount."""
    if not order.stripe_session_id:
        return
    session = _stripe(stripe.checkout.Session.retrieve, order.stripe_session_id)
    if session.status == 'complete':
        raise ValidationError({'order': f'Order {order.oid} has a payment waiting. '
                                        'Open its checkout page and press Pay to confirm it.'})
    if session.status == 'open':
        _stripe(stripe.checkout.Session.expire, session.id)
    order.stripe_session_id = ''


@transaction.atomic
def start_payment(order):
    """The address of a fresh Stripe page for this order, or of the confirmation if it was paid there."""
    order = CartOrder.objects.select_for_update().get(pk=order.pk)
    if order.payment_status != CartOrder.PaymentStatus.PENDING:
        raise ValidationError({'order': 'This order is not waiting for payment.'})
    if order.stripe_session_id:
        old = _stripe(stripe.checkout.Session.retrieve, order.stripe_session_id)
        if old.status == 'complete':
            return _success_url(order, old.id)
        if old.status == 'open':
            _stripe(stripe.checkout.Session.expire, old.id)  # only one page can ever take the money
    session = _stripe(
        stripe.checkout.Session.create,
        mode='payment',
        payment_method_types=['card'],
        customer_email=order.email,
        client_reference_id=order.oid,
        line_items=[{
            'quantity': 1,
            'price_data': {
                'currency': CURRENCY,
                'unit_amount': int(order.total * 100),
                'product_data': {'name': f'StorePilot order {order.oid}'},
            },
        }],
        success_url=_success_url(order, '{CHECKOUT_SESSION_ID}'),
        cancel_url=f'{settings.FRONTEND_URL}/checkout/{order.oid}',
    )
    order.stripe_session_id = session.id
    order.save(update_fields=['stripe_session_id'])
    return session.url


@transaction.atomic
def verify_payment(order, session_id):
    """Ask Stripe, never the browser, whether this order has been paid. Returns a short status."""
    order = CartOrder.objects.select_for_update().get(pk=order.pk)
    if order.payment_status == CartOrder.PaymentStatus.PAID:
        return 'already_paid'
    # Only the page made for this order as it stands now counts
    if order.payment_status != CartOrder.PaymentStatus.PENDING or session_id != order.stripe_session_id:
        raise ValidationError({'session_id': 'This payment does not match the order.'})
    session = _stripe(stripe.checkout.Session.retrieve, session_id)
    if session.status == 'expired':
        return 'cancelled'
    if session.payment_status != 'paid':
        return 'unpaid'
    if (session.client_reference_id, session.amount_total, session.currency) != (
            order.oid, int(order.total * 100), CURRENCY):
        logger.error('Stripe session %s does not match order %s', session_id, order.oid)
        raise ValidationError({'session_id': 'This payment does not match the order. Please contact us.'})
    order.payment_status = CartOrder.PaymentStatus.PAID
    order.save(update_fields=['payment_status'])
    notify_paid(order)  # reached once: later checks return 'already_paid' above
    return 'paid'
