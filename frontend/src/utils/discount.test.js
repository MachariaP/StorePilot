import { expect, test } from 'vitest'
import { discount } from './discount'

test('works out the percentage saved', () => {
  expect(discount({ price: '75', old_price: '100' })).toBe(25)
  expect(discount({ price: '75', old_price: '0' })).toBe(0)
})
