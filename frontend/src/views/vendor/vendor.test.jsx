import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import VendorLayout from './VendorLayout'
import Loaded from '../Loaded'
import StatCards from '../StatCards'
// imports

const render = (element) => renderToStaticMarkup(<MemoryRouter>{element}</MemoryRouter>)

test('the shop area has its own menu', () => {
  expect(render(<VendorLayout />)).toContain('href="/vendor/dashboard"')
})

test('shows figures, and explains when there is no shop', () => {
  expect(render(<StatCards stats={[['Products', 3]]} />)).toContain('>3<')
  const result = { error: { response: { status: 403 } } }
  expect(render(<Loaded result={result} what="x">{() => null}</Loaded>)).toContain('do not have a shop')
})
