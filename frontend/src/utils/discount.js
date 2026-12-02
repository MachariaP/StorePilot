// Whole percent saved against the old price, or 0
export const discount = ({ price, old_price: old }) =>
  Number(old) > Number(price) ? Math.round((1 - Number(price) / Number(old)) * 100) : 0
