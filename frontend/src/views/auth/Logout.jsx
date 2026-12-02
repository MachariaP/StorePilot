import { useEffect } from 'react'
import { Link } from 'react-router-dom'
import { logout } from '../../utils/auth'
import { notify } from '../../utils/toast'
import { AuthPage } from './AuthLayout'

const Logout = () => {
  useEffect(() => {
    logout()
    notify('Logged out')
  }, [])

  return (
    <AuthPage title="You have logged out">
      <div className="d-flex justify-content-center gap-2">
        <Link className="btn btn-primary" to="/register">
          <i className="fa-solid fa-user-plus me-2" aria-hidden="true" />Register
        </Link>
        <Link className="btn btn-outline-primary" to="/login">
          <i className="fa-solid fa-right-to-bracket me-2" aria-hidden="true" />Log in
        </Link>
      </div>
    </AuthPage>
  )
}

export default Logout
