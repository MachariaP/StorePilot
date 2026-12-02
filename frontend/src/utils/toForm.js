// Text fields plus a picture only when a new one was chosen
export const toForm = (values, image) => {
  const form = new FormData()
  for (const [name, value] of Object.entries(values)) form.append(name, value)
  if (image) form.append('image', image)
  return form
}
