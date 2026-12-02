// shortcut: a fixed exchange rate from the build settings; fetch a live one before taking dollar payments
export const KES_PER_USD = Number(import.meta.env.VITE_KES_PER_USD) || 129

const format = (currency) => new Intl.NumberFormat('en-KE', { style: 'currency', currency })
const shillings = format('KES')
const dollars = format('USD')

// `amount` is in shillings
export const money = (amount, currency = 'KES') =>
  currency === 'USD' ? `≈ ${dollars.format(Number(amount) / KES_PER_USD)}` : shillings.format(Number(amount))
