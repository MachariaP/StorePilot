import { create } from 'zustand'
import { createJSONStorage, persist } from 'zustand/middleware'

export const useCountryStore = create(
  persist(
    (set) => ({
      country: 'Kenya',
      setCountry: (country) => set({ country }),
    }),
    { name: 'country', storage: createJSONStorage(() => globalThis.localStorage) },
  ),
)
