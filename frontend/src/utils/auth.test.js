import { beforeEach, expect, test, vi } from 'vitest'

const jar = vi.hoisted(() => new Map())
vi.mock('js-cookie', () => ({
  default: { get: (k) => jar.get(k), set: (k, v) => jar.set(k, v), remove: (k) => jar.delete(k) },
}))

import { useAuthStore } from '../store/auth'
import { fakeToken } from '../test-helpers'
import { isAccessTokenExpired, refreshTokens, setUser } from './auth'
import apiInstance from './axios'

beforeEach(() => {
  jar.clear()
  useAuthStore.getState().setUser(null)
  vi.restoreAllMocks()
})

test('detects expired and unreadable tokens', () => {
  expect(isAccessTokenExpired(fakeToken(60))).toBe(false)
  expect(isAccessTokenExpired(fakeToken(-60))).toBe(true)
  expect(isAccessTokenExpired('rubbish')).toBe(true)
})

test('restores a session by refreshing once, even when asked twice', async () => {
  jar.set('refresh_token', 'old')
  const post = vi.spyOn(apiInstance, 'post').mockResolvedValue({
    data: { access: fakeToken(300, { username: 'jane' }), refresh: 'new' },
  })
  await Promise.all([setUser(), refreshTokens()])
  expect(post).toHaveBeenCalledTimes(1)
  expect(jar.get('refresh_token')).toBe('new')
  expect(useAuthStore.getState().user().username).toBe('jane')
})

test('a rejected refresh token logs the user out', async () => {
  jar.set('refresh_token', 'used')
  vi.spyOn(apiInstance, 'post').mockRejectedValue({ response: { status: 401 } })
  await expect(refreshTokens()).rejects.toBeTruthy()
  expect(jar.size).toBe(0)
})
