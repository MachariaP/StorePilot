import { expect, test } from 'vitest'
import { deadline, parts } from './countdown'

test('splits the time left and stops at zero', () => {
  expect(parts(90061)).toEqual([['1', 'days'], ['01', 'hrs'], ['01', 'min'], ['01', 'sec']])
  expect(parts(-5).map(([value]) => value)).toEqual(['00', '00', '00'])
})

test('every clock showing the same sale agrees, however late it appears', () => {
  const sale = { seconds_left: 60 }
  expect(deadline(sale, 1000)).toBe(61000)
  expect(deadline(sale, 50000)).toBe(61000)
})
