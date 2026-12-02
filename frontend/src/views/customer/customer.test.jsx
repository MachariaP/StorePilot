import RefundBox from './RefundBox'
import PasswordForm from './PasswordForm'
import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import CustomerLayout, { ProfileBadge } from './CustomerLayout'
import { InvoiceView } from './Invoice'
import { NotificationList } from './Notifications'
import { OrderStats, OrderTable } from './Orders'
import { SettingsForm } from './Settings'

const render = (element) => renderToStaticMarkup(<MemoryRouter>{element}</MemoryRouter>)

test('the account area has its own menu', () => {
  expect(render(<CustomerLayout />)).toContain('href="/customer/account"')
})

test('shows who is signed in', () => {
  const html = render(<ProfileBadge profile={{ full_name: 'Ann', image: '/a.png', user: { email: 'a@a.com' } }} />)
  for (const text of ['Ann', 'a@a.com', '/a.png']) expect(html).toContain(text)
})

const order = { oid: 'abc123', date: '2026-12-02T10:00:00Z', payment_status: 'paid', order_status: 'pending', total: '110.00' }

test('lists orders with a link to each', () => {
  const html = render(<OrderTable orders={[order]} />)
  for (const text of ['abc123', '2 Dec 2026', '110.00', 'href="/customer/orders/abc123"']) expect(html).toContain(text)
  expect(render(<OrderTable orders={[]} />)).toContain('No paid orders yet')
})

test('counts orders by status', () => {
  const html = render(<OrderStats orders={[order, { ...order, order_status: 'fulfilled' }, order]} />)
  expect(html).toMatch(/Total orders<\/dt><dd[^>]*>3/)
  expect(html).toMatch(/Pending delivery<\/dt><dd[^>]*>2/)
  expect(html).toMatch(/Fulfilled<\/dt><dd[^>]*>1/)
})

test('shows unread notifications with their order', () => {
  const html = render(<NotificationList notifications={[{ id: 1, oid: 'abc123', date: '2026-12-02T10:00:00Z' }]} />)
  for (const text of ['Order confirmed', 'href="/customer/orders/abc123"', 'Mark as read']) expect(html).toContain(text)
  expect(render(<NotificationList notifications={[]} />)).toContain('No new notifications')
})

test('settings start with the saved details; email cannot be edited', () => {
  const html = render(<SettingsForm profile={{ full_name: 'Ann', city: null, user: { email: 'a@a.com' } }} />)
  expect(html).toContain('value="Ann"')
  expect(html).toContain('a@a.com')
  expect(html).not.toContain('name="email"')
  expect(html).toContain('type="file"')
})

test('invoice lists what was charged', () => {
  const invoice = {
    ...order, full_name: 'Ann', saved: '10.00', subtotal: '100.00',
    items: [{ id: 1, qty: 1, price: '100.00', subtotal: '100.00', product: { title: 'Mug' } }],
  }
  const html = render(<InvoiceView order={invoice} />)
  for (const text of ['Invoice abc123', 'Ann', 'Mug', 'Discount', '110.00']) expect(html).toContain(text)
})

test('changing the password asks for the old one', () => {
  const html = render(<PasswordForm />)
  for (const text of ['name="old_password"', 'name="repeat"', 'autoComplete="new-password"']) expect(html).toContain(text)
})

test('a paid order can be sent back, once at a time', () => {
  expect(render(<RefundBox order={{ oid: 'a', payment_status: 'paid' }} />)).toContain('Cancel or return')
  expect(render(<RefundBox order={{ oid: 'a', payment_status: 'paid', refund: { status: 'requested' } }} />)).toContain('being reviewed')
  expect(render(<RefundBox order={{ oid: 'a', payment_status: 'refunded' }} />)).toBe('')
})
