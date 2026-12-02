import { expect, test, vi } from 'vitest'

const post = vi.hoisted(() => vi.fn())
vi.mock('./useAxios', () => ({ default: () => ({ post }) }))
vi.mock('./cartId', () => ({ getCartId: () => 'cart-1' }))

import { createOrder } from './createOrder'

test('sends the cart and delivery details and returns the order ID', async () => {
  post.mockResolvedValue({ data: { order_id: 'abc' } })
  expect((await createOrder({ city: 'Nairobi' })).orderId).toBe('abc')
  expect(post).toHaveBeenCalledWith('orders/', { cart_id: 'cart-1', city: 'Nairobi' })
})

test('passes on why an order was refused', async () => {
  post.mockRejectedValue({ response: { status: 400, data: { cart: ['Only 1 of Mug left.'] } } })
  expect((await createOrder({})).error).toBe('Only 1 of Mug left.')
})
