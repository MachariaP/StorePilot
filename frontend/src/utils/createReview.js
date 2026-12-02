import { errorText } from './errorText'
import createClient from './useAxios'

export const createReview = async (productId, { rating, review }) => {
  try {
    const { data } = await createClient().post(`reviews/${productId}/`, { rating: Number(rating), review })
    return { message: data.message, error: null }
  } catch (error) {
    const detail = error.response?.status < 500 ? error.response.data : null
    return { message: null, error: detail ? errorText(detail.detail ?? detail) : 'Could not send your review.' }
  }
}
