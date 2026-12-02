import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import { errorText } from '../../utils/errorText'
import Login from './Login'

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
