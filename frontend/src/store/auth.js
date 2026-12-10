import { create } from 'zustand'
import { devtools } from 'zustand/middleware'

const EMPTY = {
  user_id: null,
  id: null,
  username: null,
  email: null,
  full_name: null,
  phone: null,
  vendor_id: 0,
  is_staff: false,
}

const shape = (data) => (data ? { ...EMPTY, ...data } : EMPTY)

export const useAuthStore = create(
  devtools(
    (set, get) => ({
      allUserData: null,
      loading: false,

      user: () => shape(get().allUserData),

      setUser: (user) => set({ allUserData: user }),
      setLoading: (loading) => set({ loading }),
      isLoggedIn: () => get().allUserData !== null,
    }),
    { name: 'auth', enabled: import.meta.env.DEV },
  ),
)
