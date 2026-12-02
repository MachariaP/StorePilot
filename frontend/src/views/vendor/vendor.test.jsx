import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import VendorLayout from './VendorLayout'
import Loaded from '../Loaded'
import StatCards from '../StatCards'
import LineChart from '../LineChart'
import { ProductTable } from './Products'
import { SaleView } from './OrderDetail'
import { SalesTable } from './Orders'
import { EarningsView } from './Earnings'
import { ReviewReply } from './Reviews'
import { CouponTable } from './Coupons'

import CouponForm from './CouponForm'

import { SaleNotices } from './Notifications'
import { ShopForm } from './ShopSettings'
import { ShopHeader } from '../store/Shop'
import ProductForm, { startingValues } from './ProductForm'
import Rows from './Rows'


import DeliveryForm from './DeliveryForm'
import { PayoutView } from './Payouts'
// imports

const render = (element) => renderToStaticMarkup(<MemoryRouter>{element}</MemoryRouter>)

test('the shop area has its own menu', () => {
  expect(render(<VendorLayout />)).toContain('href="/vendor/dashboard"')
})

test('shows figures, and explains when there is no shop', () => {
  expect(render(<StatCards stats={[['Products', 3]]} />)).toContain('>3<')
  const result = { error: { response: { status: 403 } } }
  expect(render(<Loaded result={result} what="x">{() => null}</Loaded>)).toContain('do not have a shop')
})

test('the chart draws a line and lists its numbers', () => {
  const html = render(<LineChart title="Orders" rows={[['2026-11', 2], ['2026-12', 4]]} />)
  for (const text of ['points="20,85 580,20"', '2026-11', '<strong>4</strong>']) expect(html).toContain(text)
  expect(render(<LineChart title="Orders" rows={[]} />)).toContain('Nothing yet')
})

test('lists drafts without a public link', () => {
  const product = { id: 1, slug: 'mug', title: 'Mug', price: '100.00', stock_qty: 3, status: 'draft' }
  expect(render(<ProductTable products={[product]} />)).not.toContain('href="/detail/mug"')
  expect(render(<ProductTable products={[{ ...product, status: 'published' }]} />)).toContain('href="/detail/mug"')
})

const sale = {
  oid: 'abc123', date: '2026-12-02T10:00:00Z', full_name: 'Ann', order_status: 'pending', subtotal: '200.00',
  shipping_amount: '20.00', saved: '10.00', earned: '210.00', items: [{ id: 1, title: 'Mug', qty: 2, subtotal: '200.00' }],
}

test('shows my sales and what I earn', () => {
  expect(render(<SalesTable orders={[sale]} />)).toContain('href="/vendor/orders/abc123"')
  const html = render(<SaleView order={sale} />)
  for (const text of ['Mug', 'Ann', '210.00', 'Your coupon discount']) expect(html).toContain(text)
})

test('shows earnings by month', () => {
  const html = render(<EarningsView data={{ last_30_days: '5.00', total: '210.00', months: [{ month: '2026-12', sales: 2, total: '210.00' }] }} />)
  for (const text of ['Last 30 days', '210.00', '2026-12']) expect(html).toContain(text)
})

test('a review can be answered and says when it is not public', () => {
  const html = render(<ReviewReply review={{ id: 1, product: 'Mug', rating: 2, writer: 'Ann', review: 'Ok', reply: 'Sorry', active: false }} />)
  for (const text of ['Awaiting approval', 'value="Sorry"', 'Reply to Ann']) expect(html).toContain(text)
})

const coupon = { id: 1, code: 'TEN', discount: 10, active: true }

test('lists and counts coupons', () => {
  const html = render(<CouponTable coupons={[coupon, { ...coupon, id: 2, code: 'OFF', active: false }]} />)
  expect(html).toMatch(/Active<\/dt><dd[^>]*>1/)
  for (const text of ['TEN', 'OFF', '10%']) expect(html).toContain(text)
})

test('each coupon can be deleted', () => {
  expect(render(<CouponTable coupons={[coupon]} />)).toContain('aria-label="Delete TEN"')
})

test('the coupon form limits the discount', () => {
  const html = render(<CouponForm />)
  for (const text of ['name="code"', 'max="100"', 'type="checkbox"']) expect(html).toContain(text)
})

test('a coupon links to its edit page and fills the form', () => {
  expect(render(<CouponTable coupons={[coupon]} />)).toContain('href="/vendor/coupons/1"')
  expect(render(<CouponForm coupon={coupon} />)).toContain('value="TEN"')
})

test('shows unread sale notices with counts', () => {
  const data = { unread: 1, read: 2, total: 3, notifications: [{ id: 1, item: 'Mug', qty: 2, oid: 'abc123', date: '2026-12-02T10:00:00Z' }] }
  const html = render(<SaleNotices data={data} />)
  for (const text of ['New sale: Mug × 2', 'href="/vendor/orders/abc123"', 'Mark as read']) expect(html).toContain(text)
})

test('the shop form starts filled and says when approval is pending', () => {
  const html = render(<ShopForm shop={{ name: 'Mine', slug: 'mine', active: false }} />)
  for (const text of ['value="Mine"', 'awaiting approval']) expect(html).toContain(text)
  expect(html).not.toContain('href="/shop/mine"') // the public page appears once approved
  expect(render(<ShopForm shop={{ name: 'Mine', slug: 'mine', active: true }} />)).toContain('href="/shop/mine"')
  expect(render(<ShopForm shop={{ name: 'Mine', code: 'SP-ABC234' }} />)).toContain('SP-ABC234')
})

test('the shop page shows the shop', () => {
  const html = render(<ShopHeader shop={{ name: 'Mine', description: '<b>x</b>' }} />)
  expect(html).toContain('Mine')
  expect(html).not.toContain('<b>x')
})

test('the product form starts empty or with the saved product', () => {
  expect(startingValues().status).toBe('draft')
  expect(startingValues({ title: 'Mug', category: { id: 3 }, description: null })).toMatchObject({ title: 'Mug', category: 3, description: '' })
  expect(render(<ProductForm />)).toContain('name="shipping_amount"')
})

test('rows can be added and removed', () => {
  const html = render(<Rows legend="Sizes" fields={[['name', 'Name', 'text']]} rows={[{ name: 'XL' }]} />)
  for (const text of ['value="XL"', 'aria-label="Remove Sizes 1"', '>Add<']) expect(html).toContain(text)
})

test('a product can be edited, with its pictures offered for removal', () => {
  const product = {
    id: 1, pid: 'p1', slug: 'mug', title: 'Mug', price: '100.00', stock_qty: 3, status: 'draft', category: null,
    specification: [], color: [], size: [{ name: 'XL', price: '0.00' }], gallery: [{ id: 9, image: '/g.png' }],
  }
  expect(render(<ProductTable products={[product]} />)).toContain('href="/vendor/products/p1/edit"')
  const html = render(<ProductForm product={product} />)
  for (const text of ['value="Mug"', 'value="XL"', '/g.png', 'Tick the pictures to remove']) expect(html).toContain(text)
})

test('a product can be deleted', () => {
  const product = { id: 1, pid: 'p1', title: 'Mug', price: '1', stock_qty: 1, status: 'draft' }
  expect(render(<ProductTable products={[product]} />)).toContain('aria-label="Delete Mug"')
})

test('the delivery form starts with the saved state', () => {
  const html = render(<DeliveryForm order={{ oid: 'a', items: [{ delivery_status: 'shipped', tracking_number: 'T1' }] }} />)
  for (const text of ['value="T1"', 'value="shipped" selected', 'Courier']) expect(html).toContain(text)
})

test('shows what is waiting, ready and sent', () => {
  const html = render(<PayoutView data={{ waiting: '10.00', ready: '20.00', history: [{ id: 1, amount: '30.00', status: 'paid', reference: 'QX9', date: '2026-12-02T10:00:00Z' }] }} />)
  for (const text of ['Waiting for delivery', '20.00', 'QX9', 'Sent']) expect(html).toContain(text)
})
