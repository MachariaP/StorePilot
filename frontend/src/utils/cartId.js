const KEY = 'cart_id'

// Whoever knows this ID can see the guest cart, so it must not be guessable
const newId = () =>
  Array.from(crypto.getRandomValues(new Uint8Array(20)), (byte) => byte.toString(16).padStart(2, '0')).join('')

export const getCartId = () => {
  let id = localStorage.getItem(KEY)
  if (!id) {
    id = newId()
    localStorage.setItem(KEY, id)
  }
  return id
}

export const forgetCart = () => globalThis.localStorage?.removeItem(KEY)
