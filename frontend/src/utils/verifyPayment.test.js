import { expect, test, vi } from 'vitest'

const post = vi.hoisted(() => vi.fn())
vi.mock('./useAxios', () => ({ default: () => ({ post }) }))

import { verifyPayment } from './verifyPayment'

test('asks the server whether the order was paid', async () => {
  post.mockResolvedValue({ data: { status: 'paid', message: 'Payment successful.' } })
  expect((await verifyPayment('abc', 'cs_1')).status).toBe('paid')
  expect(post).toHaveBeenCalledWith('payment-success/', { order_id: 'abc', session_id: 'cs_1' })
})

test('never reports success when the check fails', async () => {
  post.mockRejectedValue(new Error('offline'))
  expect(await verifyPayment('abc', 'cs_1')).toEqual({ status: 'error', message: 'Could not check your payment.' })
})
