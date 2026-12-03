import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import ProductCard from './ProductCard'
import { ProductView } from './ProductDetail'
import { ReviewList } from './ProductReviews'
import SearchBox from '../base/SearchBox'
import { browsePath, Filters } from './Browse'
import { buildSlides } from './HeroBanner'
import CategoryChips from './CategoryChips'
import { Deals, FlashSale } from './Products'
import Search from './Search'

const product = {
  id: 1, slug: 'red-mug', title: 'Red Mug', image: '/mug.png', price: '20.00', old_price: '35.00',
  category: null, in_stock: true, stock_qty: 3, size: [{ id: 1, name: 'XL', price: '0.00' }], color: [],
}
const render = (element) => renderToStaticMarkup(<MemoryRouter>{element}</MemoryRouter>)

test('product card links to the product and shows the saving', () => {
  const html = render(<ProductCard product={product} />)
  expect(html).toContain('href="/detail/red-mug"')
  expect(html).toContain('Choose options') // this one comes in sizes
  expect(render(<ProductCard product={{ ...product, size: [] }} />)).toContain('Add to cart')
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

test('categories lead to their own pages, which filter and page on the server', () => {
  const list = render(<CategoryChips categories={[{ id: 1, slug: 'home', title: 'Home', image: '/h.png', product_count: 7 }]} current="home" />)
  for (const text of ['href="/category/home"', 'src="/h.png"', 'aria-current="page"', '>7<']) expect(list).toContain(text)
  const path = browsePath('home', new URLSearchParams('min_price=5&page=2&junk=1'))
  expect(path).toBe('products/?page=2&sort=newest&category=home&min_price=5')
  expect(render(<Filters params={new URLSearchParams('sort=price')} />)).toContain('value="price" selected')
})

test('the product page has a specification table, a rating line, a discount and a buy bar for phones', () => {
  const html = render(<ProductView product={{ ...product, product_rating: '4.00', rating_count: 2, gallery: [], specification: [], color: [], vendor: null }} />)
  for (const text of ['Specifications', '3 in stock', 'href="#reviews"', '4 out of 5 stars', '2 reviews', '43% off', 'action-bar']) {
    expect(html).toContain(text)
  }
})

test('deals show only discounted products, biggest saving first', () => {
  const html = render(<Deals products={[{ ...product, id: 1, title: 'Small', price: '90', old_price: '100' },
    { ...product, id: 2, title: 'Full price', old_price: '0' }, { ...product, id: 3, title: 'Big', price: '50', old_price: '100' }]} />)
  expect(html.indexOf('Big')).toBeLessThan(html.indexOf('Small'))
  expect(html).not.toContain('Full price')
})

test('a running sale leads the banner with its countdown; without one nothing is claimed', () => {
  const sale = { title: 'Flash sale', percent: 30, seconds_left: 3600, products: [{ ...product, size: [], sale_percent: 30 }] }
  expect(buildSlides(sale, []).map((slide) => slide.key)).toEqual(['sale', 'shop'])
  expect(buildSlides({ products: [] }, []).map((slide) => slide.key)).toEqual(['shop'])
  const html = render(<FlashSale sale={sale} />)
  for (const text of ['role="timer"', 'Ends in 01 hrs 00 min 00 sec', '>Hot<']) expect(html).toContain(text)
  expect(render(<FlashSale sale={{ products: [] }} />)).toBe('')
})
