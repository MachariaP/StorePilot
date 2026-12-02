import { expect, test, vi } from 'vitest'

const post = vi.hoisted(() => vi.fn())
vi.mock('./useAxios', () => ({ default: () => ({ post }) }))

import { toggleWishlist } from './toggleWishlist'

test('sends only the product and reports the outcome', async () => {
  post.mockResolvedValue({ data: { message: 'Added to your wishlist.' } })
  expect((await toggleWishlist(7)).message).toBe('Added to your wishlist.')
  expect(post).toHaveBeenCalledWith('customer/wishlist/', { product_id: 7 })
  post.mockRejectedValue(new Error('offline'))
  expect((await toggleWishlist(7)).error).toBe('Could not update your wishlist.')
})
