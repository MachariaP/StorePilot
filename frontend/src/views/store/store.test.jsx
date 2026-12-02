import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import ProductCard from './ProductCard'
import { ProductView } from './ProductDetail'
import { ReviewList } from './ProductReviews'
import SearchBox from '../base/SearchBox'
import { Categories, shelf } from './Products'
import Search from './Search'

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

test('reviews show the writer, stars and text safely', () => {
  const html = render(<ReviewList reviews={[{ id: 1, rating: 4, review: '<b>Nice</b>', date: '2026-12-02T10:00:00Z', profile: { full_name: 'Ann' } }]} />)
  for (const text of ['Ann', '4 out of 5 stars', '★★★★☆', '2 December 2026']) expect(html).toContain(text)
  expect(html).not.toContain('<b>Nice')
  expect(render(<ReviewList reviews={[]} />)).toContain('No reviews yet')
})

test('search has a labelled box and asks for a word before searching', () => {
  expect(render(<SearchBox />)).toContain('role="search"')
  expect(render(<Search />)).toContain('Type a product name')
})

test('categories filter the shelf and featured products lead', () => {
  const html = render(<Categories categories={[{ id: 1, slug: 'home', title: 'Home', image: '/h.png' }]} selected="home" />)
  expect(html).toContain('aria-current="true"')
  const products = [{ id: 1, category: { slug: 'home' } }, { id: 2, category: null }, { id: 3, featured: true, category: { slug: 'home' } }]
  expect(shelf(products, 'home').map((item) => item.id)).toEqual([3, 1])
  expect(shelf(products, null)).toHaveLength(3)
})

test('the product page has tabs, a rating line and a discount', () => {
  const html = render(<ProductView product={{ ...product, product_rating: '4.00', rating_count: 2, gallery: [], specification: [], color: [], vendor: null }} />)
  for (const text of ['role="tablist"', '4 out of 5 stars', '2 reviews', '43% off']) expect(html).toContain(text)
})
