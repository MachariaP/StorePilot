import BottomNav from './BottomNav'
import ErrorBoundary, { CrashScreen } from './ErrorBoundary'
import Sell from '../Sell'
import { ShopSignup } from '../SellerSignup'
import NotFound from './NotFound'
import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import StoreFooter from './StoreFooter'
import StoreHeader from './StoreHeader'

test('header offers log in and register to visitors', () => {
  const html = renderToStaticMarkup(<MemoryRouter><StoreHeader /><StoreFooter /></MemoryRouter>)
  expect(html).toContain('href="/login"')
  expect(html).toContain('href="/cart"')
  expect(html).toContain('href="/register"')
  expect(html).not.toContain('href="/logout"')
  expect(html).toContain('href="/customer/account"') // as on Jumia; the page itself asks visitors to sign in
  expect(html).not.toContain('href="/customer/settings"')
  expect(html).not.toContain('href="/vendor/dashboard"')
  expect(html).toContain('StorePilot')
  expect(html).toContain('aria-label="Currency"')
  for (const text of ['Sign in', 'Help centre', 'Returns and refunds', 'href="/contact"']) expect(html).toContain(text)
})

test('phones get quick links, except on product pages where the buy bar sits', () => {
  const at = (path) => renderToStaticMarkup(<MemoryRouter initialEntries={[path]}><BottomNav /></MemoryRouter>)
  for (const text of ['href="/search"', 'href="/cart"', 'href="/login"']) expect(at('/')).toContain(text)
  expect(at('/detail/mug')).toBe('')
})

test('an unknown address explains itself and leads home', () => {
  const html = renderToStaticMarkup(<MemoryRouter><NotFound /></MemoryRouter>)
  expect(html).toContain('Page not found')
  expect(html).toContain('href="/"')
})

test('sellers start by proving their phone, apart from buyer registration', () => {
  const html = renderToStaticMarkup(<MemoryRouter><Sell /></MemoryRouter>)
  for (const text of ['name="phone"', 'Send code', 'href="/register"']) expect(html).toContain(text)
  expect(html).not.toContain('name="password"') // asked for after the code is sent
})

test('after the code, visitors make an account and a shop; buyers only the shop', () => {
  const form = (loggedIn) => renderToStaticMarkup(<MemoryRouter><ShopSignup phone="0712345678" loggedIn={loggedIn} /></MemoryRouter>)
  for (const name of ['code', 'full_name', 'email', 'password', 'password2', 'name', 'description']) {
    expect(form(false)).toContain(`name="${name}"`)
  }
  expect(form(true)).not.toContain('name="password"')
})

test('a crash shows a way out instead of a blank page', () => {
  expect(ErrorBoundary.getDerivedStateFromError()).toEqual({ failed: true })
  expect(renderToStaticMarkup(<CrashScreen />)).toContain('Reload')
})
