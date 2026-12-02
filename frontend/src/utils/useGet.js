import { useCallback, useEffect, useState } from 'react'
import apiInstance from './axios'
import createClient from './useAxios'

// Fetches an API path and reports loading, data or error; `auth` sends the login token
const useGet = (path, { auth = false } = {}) => {
  const [result, setResult] = useState({ path: null })
  const [version, setVersion] = useState(0)
  const reload = useCallback(() => setVersion((old) => old + 1), [])

  useEffect(() => {
    let current = true // ignore answers that arrive after the page has moved on
    const client = auth ? createClient() : apiInstance
    client
      .get(path)
      .then((response) => current && setResult({ path, data: response.data }))
      .catch((error) => current && setResult({ path, error }))
    return () => {
      current = false
    }
  }, [path, auth, version])

  return result.path === path ? { ...result, reload } : { loading: true, reload }
}

export default useGet
