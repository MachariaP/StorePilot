import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import { categoryPath, flatCategories } from '../../utils/categories'
import SubLinks from '../store/SubLinks'
import CategoryPanel from './CategoryPanel'

const leaf = { id: 3, title: 'Safes', slug: 'safes', children: [] }
const heading = { id: 2, title: 'Security', slug: 'security', children: [leaf] }
const tree = [{ id: 1, title: 'Furniture', slug: 'furniture', children: [heading] }]
const render = (element) => renderToStaticMarkup(<MemoryRouter>{element}</MemoryRouter>)

test('the menu shows headings and their links', () => {
  const html = render(<CategoryPanel category={tree[0]} />)
  for (const text of ['href="/category/security"', 'href="/category/safes"', 'See everything in Furniture']) expect(html).toContain(text)
})

test('a category page knows where it is and offers what is beside it', () => {
  const path = categoryPath(tree, 'safes')
  expect(path.map((item) => item.slug)).toEqual(['furniture', 'security', 'safes'])
  expect(categoryPath(tree, 'nothing')).toEqual([])
  const html = render(<SubLinks path={path} />)
  expect(html).toContain('All Security')
  expect(html).toContain('aria-current="page"')
  expect(flatCategories(tree).map((item) => item.depth)).toEqual([0, 1, 2])
})
