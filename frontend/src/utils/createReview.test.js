import { expect, test, vi } from 'vitest'

const post = vi.hoisted(() => vi.fn())
vi.mock('./useAxios', () => ({ default: () => ({ post }) }))

import { createReview } from './createReview'

test('sends the rating and text, never who is writing', async () => {
  post.mockResolvedValue({ data: { message: 'Thank you.' } })
  expect((await createReview(7, { rating: '4', review: 'Nice' })).message).toBe('Thank you.')
  expect(post).toHaveBeenCalledWith('reviews/7/', { rating: 4, review: 'Nice' })
})

test('passes on why a review was refused', async () => {
  post.mockRejectedValue({ response: { status: 400, data: { review: ['You have already reviewed this product.'] } } })
  expect((await createReview(7, { rating: 4, review: 'x' })).error).toBe('You have already reviewed this product.')
})
