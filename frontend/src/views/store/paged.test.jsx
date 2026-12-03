import { renderToStaticMarkup } from 'react-dom/server'
import { expect, test } from 'vitest'
import PagedProducts from './PagedProducts'

test('shows the count and offers the other pages only when there are some', () => {
  const html = (data) => renderToStaticMarkup(<PagedProducts data={data} page={1} count empty="Nothing here." />)
  expect(html({ count: 0, results: [], previous: null, next: null })).toContain('Nothing here.')
  expect(html({ count: 25, results: [], previous: null, next: 'x' })).toContain('Page 1 of 3')
  expect(html({ count: 3, results: [], previous: null, next: null })).not.toContain('aria-label="Pages"')
})
