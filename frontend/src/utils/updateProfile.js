import { errorText } from './errorText'
import { toForm } from './toForm'
import createClient from './useAxios'

export const updateProfile = async (values, image) => {
  const form = toForm(values, image)
  try {
    await createClient().patch('user/profile/', form, { timeout: 30000 })
    return { error: null }
  } catch (error) {
    const detail = error.response?.status < 500 ? error.response.data : null
    return { error: detail ? errorText(detail.detail ?? detail) : 'Could not save your profile.' }
  }
}
