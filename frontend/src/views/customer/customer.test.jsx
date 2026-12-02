import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import CustomerLayout, { ProfileBadge } from './CustomerLayout'

const render = (element) => renderToStaticMarkup(<MemoryRouter>{element}</MemoryRouter>)

test('the account area has its own menu', () => {
  expect(render(<CustomerLayout />)).toContain('href="/customer/account"')
})

test('shows who is signed in', () => {
  const html = render(<ProfileBadge profile={{ full_name: 'Ann', image: '/a.png', user: { email: 'a@a.com' } }} />)
  for (const text of ['Ann', 'a@a.com', '/a.png']) expect(html).toContain(text)
})
