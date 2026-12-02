import { create } from 'zustand'
import { getCartId } from '../utils/cartId'
import createClient from '../utils/useAxios'

// How many lines are in the cart, for the header
export const useCartStore = create((set) => ({
  count: 0,
  refresh: async () => {
    try {
      const { data } = await createClient().get('cart/', { params: { cart_id: getCartId() } })
      set({ count: data.length })
    } catch (error) {
      console.warn('Could not count the cart', error) // keeps the last known number
    }
  },
}))
