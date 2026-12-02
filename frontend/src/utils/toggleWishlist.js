import createClient from './useAxios'

export const toggleWishlist = async (productId) => {
  try {
    const { data } = await createClient().post('customer/wishlist/', { product_id: productId })
    return { message: data.message, error: null }
  } catch {
    return { message: null, error: 'Could not update your wishlist.' }
  }
}
