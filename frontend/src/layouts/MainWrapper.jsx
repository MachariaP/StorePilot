import { useEffect, useState } from 'react'
import { setUser } from '../utils/auth'

// Holds back the app until any saved session has been restored
const MainWrapper = ({ children }) => {
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setUser()
      .catch((error) => console.error('Could not restore the session', error))
      .finally(() => setLoading(false))
  }, [])

  return loading ? <p role="status">Loading…</p> : children
}

export default MainWrapper
