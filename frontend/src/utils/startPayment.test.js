import { expect, test, vi } from 'vitest'

const post = vi.hoisted(() => vi.fn())
vi.mock('./useAxios', () => ({ default: () => ({ post }) }))

import { startPayment } from './startPayment'

test('asks for a payment page and returns its address', async () => {
  post.mockResolvedValue({ data: { url: 'https://pay.test/1' } })
  expect((await startPayment('abc')).url).toBe('https://pay.test/1')
  expect(post).toHaveBeenCalledWith('stripe-checkout/abc/')
})

test('says why payment could not start', async () => {
  post.mockRejectedValue({ response: { status: 503, data: { detail: 'Card payments are not set up yet.' } } })
  expect((await startPayment('abc')).error).toBe('Card payments are not set up yet.')
  post.mockRejectedValue({ response: { status: 500, data: '<html>' } })
  expect((await startPayment('abc')).error).toBe('Could not start the payment.')
})
