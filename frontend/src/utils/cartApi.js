import { getCartId } from './cartId'
import createClient from './useAxios'

// The login token travels along, so members see their own lines
const get = async (path) => (await createClient().get(path, { params: { cart_id: getCartId() } })).data

export const fetchCart = () => get('cart/')
