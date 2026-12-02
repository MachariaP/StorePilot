import { getCartId } from './cartId'
import { errorText } from './errorText'
import createClient from './useAxios'

export const createOrder = async (details) => {
  try {
    const { data } = await createClient().post('orders/', { cart_id: getCartId(), ...details })
    return { orderId: data.order_id, error: null }
  } catch (error) {
    const detail = error.response?.status < 500 ? error.response.data : null
    return { orderId: null, error: detail ? errorText(detail.detail ?? detail) : 'Could not create the order.' }
  }
}
