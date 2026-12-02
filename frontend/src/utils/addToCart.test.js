import { expect, test, vi } from 'vitest'

const post = vi.hoisted(() => vi.fn())
vi.mock('./useAxios', () => ({ default: () => ({ post }) }))
vi.mock('./cartId', () => ({ getCartId: () => 'cart-1' }))
const refresh = vi.hoisted(() => vi.fn())
vi.mock('../store/cart', () => ({ useCartStore: { getState: () => ({ refresh }) } }))

import { addToCart } from './addToCart'

test('sends choices only, never a price or user', async () => {
  post.mockResolvedValue({ data: { message: 'Added to cart.' } })
  const result = await addToCart(7, { size: 'XL', color: '', qty: '2' }, 'Kenya')
  expect(result.message).toBe('Added to cart.')
  expect(refresh).toHaveBeenCalled()
  expect(post).toHaveBeenCalledWith('cart/', {
    cart_id: 'cart-1', product_id: 7, qty: 2, size: 'XL', color: '', country: 'Kenya',
  })
})

test('explains why the server refused', async () => {
  post.mockRejectedValue({ response: { status: 400, data: { qty: ['Only 1 in stock.'] } } })
  expect((await addToCart(7, { qty: 5 }, 'Kenya')).error).toBe('Only 1 in stock.')
})
