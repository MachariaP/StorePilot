import { expect, test, vi } from 'vitest'

const patch = vi.hoisted(() => vi.fn())
vi.mock('./useAxios', () => ({ default: () => ({ patch }) }))

import { updateProfile } from './updateProfile'

test('sends the details, and a picture only when one was chosen', async () => {
  patch.mockResolvedValue({})
  await updateProfile({ full_name: 'Ann' })
  const form = patch.mock.calls[0][1]
  expect([form.get('full_name'), form.has('image')]).toEqual(['Ann', false])
  await updateProfile({}, new Blob(['x']))
  expect(patch.mock.calls[1][1].has('image')).toBe(true)
})

test('passes on why it was refused', async () => {
  patch.mockRejectedValue({ response: { status: 400, data: { image: ['Choose a picture under 2 MB.'] } } })
  expect((await updateProfile({})).error).toBe('Choose a picture under 2 MB.')
})
