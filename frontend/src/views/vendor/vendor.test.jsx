import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import VendorLayout from './VendorLayout'
// imports

const render = (element) => renderToStaticMarkup(<MemoryRouter>{element}</MemoryRouter>)

test('the shop area has its own menu', () => {
  expect(render(<VendorLayout />)).toContain('href="/vendor/dashboard"')
})
