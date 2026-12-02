import { expect, test } from 'vitest'
import { KES_PER_USD, money } from './money'

const plain = (text) => text.replace(/\s/g, ' ')

test('shows shillings by default and converts to dollars on request', () => {
  expect(plain(money('1290.00'))).toMatch(/Ksh 1,290\.00/i)
  expect(plain(money(KES_PER_USD * 10, 'USD'))).toMatch(/≈ US\$\s?10\.00/)
})
