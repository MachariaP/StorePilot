import { expect, test, vi } from 'vitest'

const request = vi.hoisted(() => vi.fn())
vi.mock('./useAxios', () => ({ default: () => ({ request }) }))

import { send } from './send'

test('sends the change and passes on why it was refused', async () => {
  request.mockResolvedValue({ data: { id: 1 } })
  expect((await send('patch', 'x/', { a: 1 })).data).toEqual({ id: 1 })
  expect(request.mock.calls[0][0]).toMatchObject({ method: 'patch', url: 'x/', data: { a: 1 } })
  request.mockRejectedValue({ response: { status: 400, data: { code: ['Taken.'] } } })
  expect((await send('post', 'x/')).error).toBe('Taken.')
  request.mockRejectedValue(new Error('offline'))
  expect((await send('post', 'x/', {}, 'No luck.')).error).toBe('No luck.')
})
