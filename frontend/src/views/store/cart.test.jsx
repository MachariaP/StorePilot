import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import { CartView } from './Cart'

const line = {
  id: 1, qty: 2, price: '45.00', subtotal: '90.00', size: 'XL', color: null,
  product: { title: 'Red Mug', slug: 'red-mug', image: '/mug.png' },
}
const render = (element) => renderToStaticMarkup(<MemoryRouter>{element}</MemoryRouter>)

test('lists what is in the cart', () => {
  const html = render(<CartView lines={[line]} />)
  for (const text of ['Red Mug', 'Size: XL', '× 2', '90.00']) expect(html).toContain(text)
  expect(html).not.toContain('Colour:')
})

test('says when the cart is empty', () => {
  expect(render(<CartView lines={[]} />)).toContain('Your cart is empty')
})
