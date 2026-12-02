import { beforeEach, expect, test, vi } from 'vitest'

const post = vi.hoisted(() => vi.fn())
vi.mock('./useAxios', () => ({ default: () => ({ post }) }))

import { payWithMpesa } from './mpesa'

const answer = (status) => ({ data: { status } })
beforeEach(() => {
  post.mockReset() // braces: a returned function would be run as a clean-up
})

test('sends the prompt and keeps checking until there is an answer', async () => {
  post.mockResolvedValueOnce(answer('sent')).mockRejectedValueOnce(new Error('blip'))
    .mockResolvedValueOnce(answer('paid'))
  expect(await payWithMpesa('abc', '0712345678', { wait: 0 })).toEqual({ status: 'paid', error: null })
  expect(post.mock.calls).toEqual([['mpesa/abc/', { phone: '0712345678' }], ['mpesa/abc/status/'], ['mpesa/abc/status/']])
})

test('gives up as still waiting, and says why a prompt was refused', async () => {
  post.mockResolvedValue(answer('sent'))
  expect((await payWithMpesa('abc', '07', { tries: 0 })).status).toBe('pending')
  post.mockRejectedValue({ response: { status: 400, data: { phone: ['Enter a Safaricom number.'] } } })
  expect((await payWithMpesa('abc', 'x')).error).toBe('Enter a Safaricom number.')
})
