import { afterEach, expect, test, vi } from 'vitest'
import { forgetCart, getCartId } from './cartId'

afterEach(() => vi.unstubAllGlobals())

test('keeps one long random ID until the cart is forgotten', () => {
  const jar = new Map()
  vi.stubGlobal('localStorage', {
    getItem: (k) => jar.get(k), setItem: (k, v) => jar.set(k, v), removeItem: (k) => jar.delete(k),
  })
  const first = getCartId()
  expect(first).toMatch(/^[0-9a-f]{40}$/)
  expect(getCartId()).toBe(first)
  forgetCart()
  expect(getCartId()).not.toBe(first)
})
