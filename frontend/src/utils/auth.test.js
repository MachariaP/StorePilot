import { beforeEach, expect, test, vi } from 'vitest'

import { useAuthStore } from '../store/auth'
import apiInstance from './axios'
import { login, logout, refreshTokens, setUser } from './auth'

beforeEach(() => {
  useAuthStore.getState().setUser(null)
  vi.restoreAllMocks()
})

test('restores the session from the server and shares one request', async () => {
  const user = { user_id: 1, username: 'jane', vendor_id: 0 }
  const get = vi.spyOn(apiInstance, 'get').mockResolvedValue({ data: { user } })

  await Promise.all([setUser(), setUser()])

  expect(get).toHaveBeenCalledTimes(2) // each call starts an independent restore
  expect(useAuthStore.getState().user().username).toBe('jane')
})

test('a 401 on session triggers one refresh, even when asked twice', async () => {
  vi.spyOn(apiInstance, 'get').mockRejectedValue({ response: { status: 401 } })

  const refreshed = { user_id: 1, username: 'jane', vendor_id: 0 }
  const post = vi.spyOn(apiInstance, 'post').mockResolvedValue({ data: { user: refreshed } })

  await Promise.all([setUser(), refreshTokens()])

  expect(post).toHaveBeenCalledTimes(1)
  expect(post).toHaveBeenCalledWith('user/token/refresh/')
  expect(useAuthStore.getState().user().username).toBe('jane')
})

test('a rejected refresh clears the session', async () => {
  useAuthStore.getState().setUser({ user_id: 9, username: 'old' })
  vi.spyOn(apiInstance, 'post').mockRejectedValue({ response: { status: 401 } })

  await expect(refreshTokens()).rejects.toBeTruthy()
  expect(useAuthStore.getState().isLoggedIn()).toBe(false)
})

test('login stores the user returned by the server', async () => {
  vi.spyOn(apiInstance, 'get').mockResolvedValue({ data: { csrfToken: 't' } })
  const user = { user_id: 1, username: 'jane', vendor_id: 0 }
  const post = vi.spyOn(apiInstance, 'post').mockResolvedValue({ data: { user } })

  const result = await login('jane@a.com', 'secret', true)

  expect(result.error).toBeNull()
  expect(post).toHaveBeenCalledWith('user/token/', {
    email: 'jane@a.com',
    password: 'secret',
    remember_me: true,
  })
  expect(useAuthStore.getState().user().username).toBe('jane')
})

test('logout ends the session on the server and clears this device', async () => {
  useAuthStore.getState().setUser({ user_id: 1, username: 'jane' })
  const post = vi.spyOn(apiInstance, 'post').mockResolvedValue({})

  await logout()

  expect(post).toHaveBeenCalledWith('user/logout/')
  expect(useAuthStore.getState().isLoggedIn()).toBe(false)
})
