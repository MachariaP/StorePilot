import { afterEach, expect, test } from 'vitest'
import { useAuthStore } from './auth'

afterEach(() => {
  useAuthStore.getState().setUser(null)
})

test('store reports who is logged in', () => {
  const store = useAuthStore.getState
  expect(store().isLoggedIn()).toBe(false)

  store().setUser({ user_id: 1, username: 'jane' })
  expect(store().isLoggedIn()).toBe(true)

  const current = store().user()
  expect(current.user_id).toBe(1)
  expect(current.username).toBe('jane')
  expect(current.vendor_id).toBe(0)

  store().setUser(null)
  expect(store().isLoggedIn()).toBe(false)
  expect(store().user().user_id).toBe(null)
})
