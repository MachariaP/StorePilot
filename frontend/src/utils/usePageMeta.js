import { useEffect } from 'react'

const DEFAULT = 'Shop from independent sellers in Kenya. Pay by M-Pesa or card.'

// The browser tab title and the description search engines read
const usePageMeta = (title, description = DEFAULT) => {
  useEffect(() => {
    document.title = title ? `${title} · StorePilot` : 'StorePilot'
    document.querySelector('meta[name="description"]')?.setAttribute('content', description.slice(0, 160))
  }, [title, description])
}

export default usePageMeta
