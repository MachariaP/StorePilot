import { useEffect } from 'react'
import { Link } from 'react-router-dom'
import { logout } from '../../utils/auth'

const Logout = () => {
  useEffect(() => {
    logout()
  }, [])

  return (
    <main>
      <h1>You have logged out</h1>
      <nav>
        <Link to="/register">Register</Link>
        <Link to="/login">Log in</Link>
      </nav>
    </main>
  )
}

export default Logout
