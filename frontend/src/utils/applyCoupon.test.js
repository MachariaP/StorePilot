import { expect, test, vi } from 'vitest'

const post = vi.hoisted(() => vi.fn())
vi.mock('./useAxios', () => ({ default: () => ({ post }) }))

import { applyCoupon } from './applyCoupon'

test('sends the order and code and returns what happened', async () => {
  post.mockResolvedValue({ data: { message: 'Coupon activated.', icon: 'success' } })
  expect(await applyCoupon('abc', 'TEN')).toEqual({ message: 'Coupon activated.', icon: 'success', error: null })
  expect(post).toHaveBeenCalledWith('coupon/', { order_id: 'abc', coupon_code: 'TEN' })
})

test('passes on why a coupon was refused', async () => {
  post.mockRejectedValue({ response: { status: 400, data: { coupon_code: 'Coupon does not exist.' } } })
  expect((await applyCoupon('abc', 'NO')).error).toBe('Coupon does not exist.')
})
