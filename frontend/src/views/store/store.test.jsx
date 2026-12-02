import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import ProductCard from './ProductCard'
import { ProductView } from './ProductDetail'

const product = {
  id: 1, slug: 'red-mug', title: 'Red Mug', image: '/mug.png', price: '20.00', old_price: '35.00',
  category: null, in_stock: true, stock_qty: 3, size: [{ id: 1, name: 'XL', price: '0.00' }], color: [],
}
const render = (element) => renderToStaticMarkup(<MemoryRouter>{element}</MemoryRouter>)

test('product card links to the product and shows the saving', () => {
  const html = render(<ProductCard product={product} />)
  expect(html).toContain('href="/detail/red-mug"')
  expect(html).toContain('Add to cart')
  expect(html).toMatch(/Ksh\s20\.00/i)
  expect(html).toContain('<s ')
  expect(render(<ProductCard product={{ ...product, old_price: '0.00' }} />)).not.toContain('<s ')
})

test('product page shows pictures, specifications, sizes and colours', () => {
  const html = render(
    <ProductView
      product={{
        ...product, in_stock: false, description: '<script>x</script>',
        gallery: [{ id: 1, image: '/side.png' }],
        specification: [{ id: 1, title: 'Made in', content: 'Kenya' }],
        size: [{ id: 1, name: 'XL' }],
        color: [{ id: 1, name: 'Green', color_code: 'green' }],
      }}
    />,
  )
  for (const text of ['/side.png', 'Made in', 'Kenya', 'XL', 'Green', 'Out of stock']) expect(html).toContain(text)
  expect(html).not.toContain('<script>')
  expect(html).toContain('type="radio"')
  expect(html).toContain('name="qty"')
  expect(html).toContain('name="size-1"')
  expect(html).toContain('Out of stock</button>')
})
