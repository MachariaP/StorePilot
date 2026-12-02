import { expect, test } from 'vitest'
import { parts } from './countdown'

test('splits the time left and stops at zero', () => {
  expect(parts(90061)).toEqual([['1', 'days'], ['01', 'hrs'], ['01', 'min'], ['01', 'sec']])
  expect(parts(-5).map(([value]) => value)).toEqual(['00', '00', '00'])
})
