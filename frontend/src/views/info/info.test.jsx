import { renderToStaticMarkup } from 'react-dom/server'
import { expect, test } from 'vitest'
import Contact from './Contact'
import InfoPage from './InfoPage'

test('policies are marked as drafts and help is not', () => {
  for (const name of ['terms', 'privacy', 'returns']) expect(renderToStaticMarkup(<InfoPage name={name} />)).toContain('not yet in force')
  expect(renderToStaticMarkup(<InfoPage name="help" />)).not.toContain('not yet in force')
  expect(renderToStaticMarkup(<Contact />)).toContain('name="message"')
})
