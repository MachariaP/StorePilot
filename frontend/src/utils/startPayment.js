import { errorText } from './errorText'
import createClient from './useAxios'

export const startPayment = async (orderId) => {
  try {
    const { data } = await createClient().post(`stripe-checkout/${encodeURIComponent(orderId)}/`)
    return { url: data.url, error: null }
  } catch (error) {
    // 502 and 503 carry a sentence written for shoppers; a crash does not
    const detail = error.response?.status === 500 ? null : error.response?.data
    return { url: null, error: detail ? errorText(detail.detail ?? detail) : 'Could not start the payment.' }
  }
}
