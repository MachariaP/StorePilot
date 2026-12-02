import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import CustomerLayout from './CustomerLayout'

const render = (element) => renderToStaticMarkup(<MemoryRouter>{element}</MemoryRouter>)

test('the account area has its own menu', () => {
  expect(render(<CustomerLayout />)).toContain('href="/customer/account"')
})
