import { useCartStore } from '../store/cart'
import { getCartId } from './cartId'
import createClient from './useAxios'

// The login token travels along, so members see their own lines
const get = async (path) => (await createClient().get(path, { params: { cart_id: getCartId() } })).data

export const fetchCart = async () => {
  const [lines, totals] = await Promise.all([get('cart/'), get('cart/totals/')])
  useCartStore.setState({ count: lines.length }) // covers updates and removals on the cart page
  return { lines, totals }
}

export const removeLine = (lineId) => createClient().delete(`cart/${lineId}/`, { params: { cart_id: getCartId() } })
