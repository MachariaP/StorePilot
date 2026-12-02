import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import PrivateRoute from './PrivateRoute'

test('hides private pages from logged-out visitors', () => {
  const html = renderToStaticMarkup(
    <MemoryRouter>
      <PrivateRoute>secret</PrivateRoute>
    </MemoryRouter>,
  )
  expect(html).not.toContain('secret')
})
