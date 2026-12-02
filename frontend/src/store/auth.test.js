import { expect, test } from 'vitest'
import { useAuthStore } from './auth'

test('store reports who is logged in', () => {
  const store = useAuthStore.getState
  expect(store().isLoggedIn()).toBe(false)
  store().setUser({ user_id: 1, username: 'jane' })
  expect(store().isLoggedIn()).toBe(true)
  expect(store().user()).toEqual({ user_id: 1, username: 'jane' })
  store().setUser(null)
  expect(store().user().user_id).toBe(null)
})
