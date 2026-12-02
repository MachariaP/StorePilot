import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import VendorLayout from './VendorLayout'
import Loaded from '../Loaded'
import StatCards from '../StatCards'
import BarChart from '../BarChart'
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

test('bars are scaled to the largest and keep their numbers', () => {
  const html = render(<BarChart title="Orders" rows={[['2026-11', 2], ['2026-12', 4]]} />)
  for (const text of ['width:50%', 'width:100%', '2026-11']) expect(html).toContain(text)
})
