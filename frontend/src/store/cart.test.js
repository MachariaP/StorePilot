import { expect, test, vi } from 'vitest'

const get = vi.hoisted(() => vi.fn())
vi.mock('../utils/useAxios', () => ({ default: () => ({ get }) }))
vi.mock('../utils/cartId', () => ({ getCartId: () => 'cart-1' }))

import { useCartStore } from './cart'

test('counts the lines and keeps the number if the server cannot be reached', async () => {
  get.mockResolvedValue({ data: [{}, {}] })
  await useCartStore.getState().refresh()
  expect(get).toHaveBeenCalledWith('cart/', { params: { cart_id: 'cart-1' } })
  expect(useCartStore.getState().count).toBe(2)
  const warn = vi.spyOn(console, 'warn').mockImplementation(() => {})
  get.mockRejectedValue(new Error('offline'))
  await useCartStore.getState().refresh()
  expect(useCartStore.getState().count).toBe(2)
  expect(warn).toHaveBeenCalled()
  warn.mockRestore()
})
