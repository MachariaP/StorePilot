import { expect, test, vi } from 'vitest'

import { useAuthStore } from '../store/auth'
import apiInstance from './axios'
import createClient from './useAxios'

const noNetworkAdapter = async (config) => ({ data: null, status: 200, config })

test('reuses the shared client so cookies travel with every request', () => {
  const client = createClient()
  expect(client).toBe(apiInstance)
  expect(client.defaults.withCredentials).toBe(true)
})

test('a 401 is refreshed once and the original request retries', async () => {
  const client = createClient()

  const user = { user_id: 1, username: 'jane', vendor_id: 0 }
  const post = vi.spyOn(apiInstance, 'post').mockResolvedValue({ data: { user } })

  let attempts = 0
  const response = await client.get('x', {
    adapter: async (config) => {
      attempts += 1
      if (attempts === 1) {
        const error = new Error('unauthorised')
        error.response = { status: 401 }
        error.config = config
        throw error
      }
      return { data: { ok: true }, status: 200, config }
    },
  })

  expect(attempts).toBe(2)
  expect(post).toHaveBeenCalledWith('user/token/refresh/')
  expect(response.data).toEqual({ ok: true })
  expect(useAuthStore.getState().user().username).toBe('jane')

  vi.restoreAllMocks()
  useAuthStore.getState().setUser(null)
})
