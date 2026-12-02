import ErrorBoundary, { CrashScreen } from './ErrorBoundary'
import Sell from '../Sell'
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
  expect(html).not.toContain('href="/customer/account"')
  expect(html).toContain('StorePilot')
  expect(html).toContain('aria-label="Currency"')
})

test('an unknown address explains itself and leads home', () => {
  const html = renderToStaticMarkup(<MemoryRouter><NotFound /></MemoryRouter>)
  expect(html).toContain('Page not found')
  expect(html).toContain('href="/"')
})

test('visitors are told to sign in before opening a shop', () => {
  const html = renderToStaticMarkup(<MemoryRouter><Sell /></MemoryRouter>)
  expect(html).toContain('href="/register"')
  expect(html).not.toContain('name="mobile"')
})

test('a crash shows a way out instead of a blank page', () => {
  expect(ErrorBoundary.getDerivedStateFromError()).toEqual({ failed: true })
  expect(renderToStaticMarkup(<CrashScreen />)).toContain('Reload')
})
