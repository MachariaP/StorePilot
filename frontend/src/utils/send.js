import { errorText } from './errorText'
import createClient from './useAxios'

// One signed-in change request. Returns the answer, or a sentence saying why it was refused.
export const send = async (method, path, body, fallback = 'Could not save.') => {
  try {
    const { data } = await createClient().request({ method, url: path, data: body, timeout: 30000 })
    return { data, error: null }
  } catch (error) {
    const detail = error.response?.status < 500 ? error.response.data : null
    return { data: null, error: detail ? errorText(detail.detail ?? detail) : fallback }
  }
}
