import { expect, test, vi } from 'vitest'

const jar = vi.hoisted(() => new Map())
vi.mock('js-cookie', () => ({
  default: { get: (k) => jar.get(k), set: (k, v) => jar.set(k, v), remove: (k) => jar.delete(k) },
}))

import { fakeToken } from '../test-helpers'
import apiInstance from './axios'
import createClient from './useAxios'

const send = async () => {
  const response = await createClient().get('x', { adapter: async (config) => ({ data: null, status: 200, config }) })
  return response.config.headers.Authorization
}

test('sends the current token, renewing it first when expired', async () => {
  const valid = fakeToken(300)
  jar.set('access_token', valid).set('refresh_token', 'r')
  expect(await send()).toBe(`Bearer ${valid}`)

  const renewed = fakeToken(600)
  vi.spyOn(apiInstance, 'post').mockResolvedValue({ data: { access: renewed, refresh: 'r2' } })
  jar.set('access_token', fakeToken(-60))
  expect(await send()).toBe(`Bearer ${renewed}`)
})
