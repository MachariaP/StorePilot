import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import { errorText } from '../../utils/errorText'
import CreatePassword from './CreatePassword'
import ForgotPassword from './ForgotPassword'
import Login from './Login'
import Register from './Register'

const render = (page) => renderToStaticMarkup(<MemoryRouter>{page}</MemoryRouter>)

test('login page has labelled fields', () => {
  const html = render(<Login />)
  expect(html).toContain('type="email"')
  expect(html).toContain('autoComplete="current-password"')
})

test('turns API errors into readable text', () => {
  expect(errorText('No account')).toBe('No account')
  expect(errorText({ email: ['Taken.'], password: ['Too short.'] })).toBe('Taken. Too short.')
})

test('register page asks for every field the API needs', () => {
  const html = render(<Register />)
  for (const name of ['fullName', 'email', 'phone', 'password', 'password2']) {
    expect(html).toContain(`name="${name}"`)
  }
})

test('login links to the forgotten password page, which asks for an email', () => {
  expect(render(<Login />)).toContain('href="/forgot-password"')
  expect(render(<ForgotPassword />)).toContain('type="email"')
})

test('new password page asks for the password twice', () => {
  const html = render(<CreatePassword />)
  expect(html).toContain('name="password"')
  expect(html).toContain('name="confirm"')
})
