"""Payments: Stripe's hosted card page and M-Pesa prompts. The amount always comes from the order."""
import logging
from datetime import timedelta

import stripe
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import APIException, ValidationError

from . import mpesa
from .errors import PaymentError, PaymentsOff
from .models import Cart, CartOrder, Product
from .notifications import notify_paid

CURRENCY = 'kes'  # the shop's currency
logger = logging.getLogger(__name__)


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


def _require_stock(order):
    """Refuse to take money for what is no longer there."""
    for item in order.items.select_related('product'):
        if item.qty > item.product.stock_qty:
            raise ValidationError({'order': f'Only {item.product.stock_qty} of {item.product.title} left. '
                                            'Change your cart and create the order again.'})


def _take_stock(order):
    # shortcut: stock is checked when payment starts but not reserved, so two buyers paying at once can
    # both succeed; it is logged. Reserve stock for the length of a payment if that starts to happen.
    for item in order.items.all():
        product = Product.objects.select_for_update().get(pk=item.product_id)
        if item.qty > product.stock_qty:
            logger.error('Order %s is paid but %s is oversold', order.oid, product.title)
        product.stock_qty = max(product.stock_qty - item.qty, 0)
        product.save(update_fields=['stock_qty', 'in_stock'])


def _mark_paid(order):
    order.payment_status = CartOrder.PaymentStatus.PAID
    order.save(update_fields=['payment_status', 'mpesa_request_id'])
    _take_stock(order)
    if order.cart_id:  # what was bought leaves the cart
        Cart.objects.filter(cart_id=order.cart_id, product__in=order.items.values('product')).delete()
    notify_paid(order)  # reached once: paid orders are never checked again


def close_prompt(order):
    """Refuse to go on while an M-Pesa prompt could still pay, or already has."""
    if not order.mpesa_request_id:
        return
    result = mpesa.query(order.mpesa_request_id)
    if result == 'pending':
        raise ValidationError({'order': 'An M-Pesa prompt is still waiting on the phone. Try again in a minute.'})
    if result == 'paid':
        raise ValidationError({'order': f'Order {order.oid} was paid by M-Pesa. '
                                        'Open its checkout page and pay with M-Pesa to confirm it.'})
    order.mpesa_request_id = ''


def _pending_order(order):
    order = CartOrder.objects.select_for_update().get(pk=order.pk)
    if order.payment_status != CartOrder.PaymentStatus.PENDING:
        raise ValidationError({'order': 'This order is not waiting for payment.'})
    return order


@transaction.atomic
def start_mpesa(order, phone):
    """Send a prompt to the phone, unless an earlier one turns out to have paid. Returns a short status."""
    order = _pending_order(order)
    if order.mpesa_request_id and mpesa.query(order.mpesa_request_id) == 'paid':
        _mark_paid(order)
        return 'paid'
    close_session(order)  # also refuses while an earlier prompt is waiting
    _require_stock(order)
    order.mpesa_request_id = mpesa.send_prompt(order, phone)
    order.save(update_fields=['mpesa_request_id', 'stripe_session_id'])
    return 'sent'


@transaction.atomic
def check_mpesa(order):
    order = CartOrder.objects.select_for_update().get(pk=order.pk)
    if order.payment_status == CartOrder.PaymentStatus.PAID:
        return 'paid'
    if not order.mpesa_request_id:
        raise ValidationError({'order': 'No M-Pesa payment was started for this order.'})
    result = mpesa.query(order.mpesa_request_id)
    if result == 'paid':
        _mark_paid(order)
    return result


def close_session(order):
    """Call before an order changes: no old payment page or phone prompt may pay the old amount."""
    close_prompt(order)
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
    order = _pending_order(order)
    close_prompt(order)
    if order.stripe_session_id:
        old = _stripe(stripe.checkout.Session.retrieve, order.stripe_session_id)
        if old.status == 'complete':
            return _success_url(order, old.id)
        if old.status == 'open':
            _stripe(stripe.checkout.Session.expire, old.id)  # only one page can ever take the money
    _require_stock(order)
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
    order.save(update_fields=['stripe_session_id', 'mpesa_request_id'])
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
    _mark_paid(order)
    return 'paid'


def reconcile(days=30):
    """Ask Stripe and Safaricom about unpaid orders that had a payment started. Returns how many were paid."""
    waiting = (CartOrder.objects.filter(payment_status=CartOrder.PaymentStatus.PENDING,
                                        date__gte=timezone.now() - timedelta(days=days))
               .exclude(mpesa_request_id='', stripe_session_id=''))
    paid = 0
    for order in waiting:
        try:
            if order.mpesa_request_id:
                result = check_mpesa(order)
            else:
                result = verify_payment(order, order.stripe_session_id)
            paid += result == 'paid'
        except APIException:  # one order's problem must not stop the others
            logger.exception('Could not check order %s', order.oid)
    return paid
