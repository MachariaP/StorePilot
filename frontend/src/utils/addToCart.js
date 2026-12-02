import { useCartStore } from '../store/cart'
import { getCartId } from './cartId'
import { errorText } from './errorText'
import createClient from './useAxios'

// Sends only the shopper's choices; the server works out every price and who they are
export const addToCart = async (productId, { size, color, qty }, country) => {
  try {
    const client = createClient() // attaches the login token when there is one
    const { data } = await client.post('cart/', {
      cart_id: getCartId(), product_id: productId, qty: Number(qty), size, color, country,
    })
    useCartStore.getState().refresh() // not awaited: the header can catch up
    return { message: data.message, error: null }
  } catch (error) {
    const detail = error.response?.status < 500 ? error.response.data : null
    return { message: null, error: detail ? errorText(detail.detail ?? detail) : 'Could not add to cart.' }
  }
}
