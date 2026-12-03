import { expect, test } from 'vitest'
import env from '../.env.production?raw'
import headers from '../public/_headers?raw'

test('the security headers let the built website reach the API it is built for', () => {
  const api = new URL(env.match(/^VITE_API_URL=(.+)$/m)[1])
  expect(headers.match(/connect-src ([^;]+)/)[1].split(' ')).toContain(api.origin)
})
