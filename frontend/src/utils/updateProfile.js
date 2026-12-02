import { errorText } from './errorText'
import createClient from './useAxios'

export const updateProfile = async (values, image) => {
  const form = new FormData()
  for (const [name, value] of Object.entries(values)) form.append(name, value)
  if (image) form.append('image', image) // only a newly chosen picture is sent
  try {
    await createClient().patch('user/profile/', form, { timeout: 30000 })
    return { error: null }
  } catch (error) {
    const detail = error.response?.status < 500 ? error.response.data : null
    return { error: detail ? errorText(detail.detail ?? detail) : 'Could not save your profile.' }
  }
}
