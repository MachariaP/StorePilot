"""Order emails, written from the templates in store/templates/email/."""
from django.core.mail import send_mail
from django.template.loader import render_to_string


def _send(template, subject, to, context):
    send_mail(subject, render_to_string(f'email/{template}.txt', context), None, [to],
              html_message=render_to_string(f'email/{template}.html', context))


def send_order_confirmation(order):
    _send('order_confirmation', f'Your StorePilot order {order.oid}', order.email,
          {'order': order, 'items': order.items.select_related('product')})


def send_vendor_sale(order, vendor):
    """Only this vendor's lines: not other shops' sales or the buyer's grand total."""
    items = order.items.filter(vendor=vendor).select_related('product')
    _send('vendor_sale', f'New sale on StorePilot: order {order.oid}', vendor.user.email,
          {'order': order, 'vendor': vendor, 'items': items,
           'goods': sum(item.subtotal for item in items), 'discount': sum(item.saved for item in items)})


def send_shipped(order, vendor):
    _send('order_shipped', f'Your StorePilot order {order.oid} is on its way', order.email,
          {'order': order, 'vendor': vendor, 'items': order.items.filter(vendor=vendor).select_related('product')})


def send_refund_decision(request):
    """Tell the buyer what was decided and, after a refund, each shop not to send the goods."""
    order = request.order
    _send('refund_decision', f'Your StorePilot order {order.oid}', order.email, {'order': order, 'request': request})
    if request.status == 'refunded':
        for vendor in {item.vendor for item in order.items.select_related('vendor__user')}:
            send_mail(f'Order {order.oid} was refunded',
                      f'Hello {vendor.name},\n\nOrder {order.oid} was cancelled and refunded. '
                      'Do not send anything still waiting.', None, [vendor.user.email])
