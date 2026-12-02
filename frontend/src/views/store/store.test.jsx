import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import ProductCard from './ProductCard'

const product = {
  id: 1, slug: 'red-mug', title: 'Red Mug', image: '/mug.png', price: '20.00', old_price: '35.00',
  category: null,
}
const render = (element) => renderToStaticMarkup(<MemoryRouter>{element}</MemoryRouter>)

test('product card links to the product and shows the saving', () => {
  const html = render(<ProductCard product={product} />)
  expect(html).toContain('href="/detail/red-mug"')
  expect(html).toContain('$20.00')
  expect(html).toContain('<s ')
  expect(render(<ProductCard product={{ ...product, old_price: '0.00' }} />)).not.toContain('<s ')
})
