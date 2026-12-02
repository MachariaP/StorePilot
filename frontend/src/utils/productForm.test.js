import { expect, test } from 'vitest'
import { productForm } from './productForm'

test('packs the fields, the lists and the pictures', () => {
  const form = productForm({ title: 'Cup' }, { sizes: [{ name: 'XL' }] }, null, [new Blob(['a']), new Blob(['b'])])
  expect(form.get('title')).toBe('Cup')
  expect(JSON.parse(form.get('details')).sizes[0].name).toBe('XL')
  expect([form.getAll('gallery').length, form.has('image')]).toEqual([2, false])
})

test('nested refusals read as sentences', async () => {
  const { errorText } = await import('./errorText')
  expect(errorText({ details: { sizes: [{}, { price: ['Too low.'] }] }, title: ['Required.'] })).toBe('Too low. Required.')
})
