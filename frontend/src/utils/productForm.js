import { toForm } from './toForm'

// The fields and main picture, the lists as JSON, and any extra pictures
export const productForm = (values, details, image, gallery = []) => {
  const form = toForm(values, image)
  form.append('details', JSON.stringify(details))
  for (const file of gallery) form.append('gallery', file)
  return form
}
