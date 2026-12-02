import { create } from 'zustand'
import { createJSONStorage, persist } from 'zustand/middleware'

// Shop prices are stored in Kenyan shillings; US dollars are a converted estimate
export const useCurrencyStore = create(
  persist(
    (set) => ({
      currency: 'KES',
      setCurrency: (currency) => set({ currency }),
    }),
    { name: 'currency', storage: createJSONStorage(() => globalThis.localStorage) },
  ),
)
