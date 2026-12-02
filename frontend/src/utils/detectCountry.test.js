import { afterEach, expect, test, vi } from 'vitest'
import { detectCountry } from './detectCountry'

afterEach(() => vi.unstubAllGlobals())

test('sends only a rounded position and returns the country', async () => {
  vi.stubGlobal('navigator', {
    geolocation: { getCurrentPosition: (ok) => ok({ coords: { latitude: -1.286389, longitude: 36.817223 } }) },
  })
  const fetch = vi.fn().mockResolvedValue({ ok: true, json: async () => ({ address: { country: 'Kenya' } }) })
  vi.stubGlobal('fetch', fetch)
  expect(await detectCountry()).toBe('Kenya')
  expect(fetch.mock.calls[0][0]).toContain('lat=-1.3&lon=36.8')
})

test('fails when the shopper refuses', async () => {
  vi.stubGlobal('navigator', { geolocation: { getCurrentPosition: (ok, no) => no(new Error('denied')) } })
  await expect(detectCountry()).rejects.toThrow('denied')
})
