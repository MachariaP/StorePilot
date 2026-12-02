import { useEffect, useState } from 'react'
import apiInstance from './axios'

// Fetches a public API path and reports loading, data or error
const useGet = (path) => {
  const [result, setResult] = useState({ path: null })

  useEffect(() => {
    let current = true // ignore answers that arrive after the page has moved on
    apiInstance
      .get(path)
      .then((response) => current && setResult({ path, data: response.data }))
      .catch((error) => current && setResult({ path, error }))
    return () => {
      current = false
    }
  }, [path])

  return result.path === path ? result : { loading: true }
}

export default useGet
