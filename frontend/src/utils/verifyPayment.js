import { errorText } from './errorText'
import createClient from './useAxios'

export const verifyPayment = async (orderId, sessionId) => {
  try {
    const { data } = await createClient().post('payment-success/', { order_id: orderId, session_id: sessionId })
    return { status: data.status, message: data.message }
  } catch (error) {
    const detail = error.response?.status === 500 ? null : error.response?.data
    return { status: 'error', message: detail ? errorText(detail.detail ?? detail) : 'Could not check your payment.' }
  }
}
