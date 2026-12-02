import { errorText } from './errorText'
import createClient from './useAxios'

export const applyCoupon = async (orderId, code) => {
  try {
    const { data } = await createClient().post('coupon/', { order_id: orderId, coupon_code: code })
    return { message: data.message, icon: data.icon, error: null }
  } catch (error) {
    const detail = error.response?.status < 500 ? error.response.data : null
    return { error: detail ? errorText(detail.detail ?? detail) : 'Could not apply the coupon.' }
  }
}
