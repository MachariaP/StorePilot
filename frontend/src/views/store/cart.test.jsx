import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import { CartView } from './Cart'
import { OrderView } from './Checkout'
import MpesaWait from './MpesaWait'
import { PaymentResult, SuccessView } from './PaymentSuccess'

const line = {
  id: 1, qty: 2, price: '45.00', subtotal: '90.00', size: 'XL', color: null,
  product: { title: 'Red Mug', slug: 'red-mug', image: '/mug.png' },
}
const totals = { subtotal: '90.00', shipping_amount: '5.00', tax_fee: '14.40', service_fee: '9.00', total: '118.40' }
const render = (element) => renderToStaticMarkup(<MemoryRouter>{element}</MemoryRouter>)

test('lists what is in the cart', () => {
  const html = render(<CartView lines={[line]} totals={totals} />)
  for (const text of ['Red Mug', 'Size: XL', '× 2', '90.00']) expect(html).toContain(text)
  expect(html).not.toContain('Colour:')
  expect(html).toContain('name="qty"')
  expect(html).toContain('aria-label="Update Red Mug"')
  expect(html).toContain('aria-label="Remove Red Mug"')
  expect(html).toContain('Proceed to checkout')
  for (const name of ['full_name', 'email', 'mobile', 'address', 'city', 'state', 'country']) {
    expect(html).toContain(`name="${name}"`)
  }
  for (const text of ['Cart summary', '14.40', '118.40']) expect(html).toContain(text)
})

test('says when the cart is empty', () => {
  expect(render(<CartView lines={[]} />)).toContain('Your cart is empty')
})

test('checkout shows the items, delivery details and totals', () => {
  const order = {
    ...totals, payment_status: 'pending', full_name: 'Ann', city: 'Nairobi',
    items: [{ id: 1, qty: 2, size: 'XL', color: null, subtotal: '90.00', product: { title: 'Red Mug' } }],
  }
  const html = render(<OrderView order={order} />)
  for (const text of ['Red Mug', 'Ann', 'Nairobi', 'Order summary', '118.40', 'Pay with Stripe', 'Pay with M-Pesa']) {
    expect(html).toContain(text)
  }
  expect(html).toContain('Coupon code')
  expect(html).not.toContain('Discount')
  const discounted = render(<OrderView order={{ ...order, saved: '9.00' }} />)
  expect(discounted).toContain('Discount')
  expect(discounted).toContain('9.00')
  expect(render(<OrderView order={{ ...order, payment_status: 'paid' }} />)).not.toContain('Coupon code')
  expect(render(<OrderView order={{ ...order, payment_status: 'paid' }} />)).not.toContain('Pay with Stripe')
  expect(render(<OrderView order={{ ...order, payment_status: 'paid' }} />)).not.toContain('M-Pesa')
})

test('success page only thanks for orders that are paid', () => {
  const order = { ...totals, oid: 'abc123', items: [], payment_status: 'paid' }
  expect(render(<SuccessView order={{ ...order, email: 'ann@a.com' }} />)).toContain('ann@a.com')
  expect(render(<SuccessView order={order} />)).toContain('your order is paid')
  expect(render(<SuccessView order={{ ...order, payment_status: 'pending' }} />)).toContain('not paid yet')
})

test('payment page waits for the check and offers a way back when it fails', () => {
  expect(render(<PaymentResult orderId="abc" />)).toContain('Verifying your payment')
  const html = render(<PaymentResult orderId="abc" result={{ status: 'unpaid', message: 'Not gone through.' }} />)
  expect(html).toContain('Not gone through.')
  expect(html).toContain('href="/checkout/abc"')
  expect(html).not.toContain('your order is paid')
})

test('a paid order shows how delivery is going', () => {
  const order = { ...totals, payment_status: 'paid', items: [{ id: 1, qty: 1, subtotal: '1', product: { title: 'Mug' }, delivery_status: 'shipped', courier: 'G4S', tracking_number: 'T1' }] }
  const html = render(<OrderView order={order} />)
  for (const text of ['shipped', 'G4S', 'tracking T1']) expect(html).toContain(text)
})

test('the M-Pesa waiting screen explains the steps and never asks for a PIN', () => {
  const html = render(<MpesaWait phone="0712345678" total="118.40" />)
  for (const text of ['Check your phone', '0712345678', '1:30', 'Never type it on a website']) expect(html).toContain(text)
  expect(html).not.toContain('<input')
})
