import { useState } from 'react'
import { Link, Navigate, useLocation } from 'react-router-dom'
import { useAuthStore } from '../../store/auth'
import { login } from '../../utils/auth'
import { errorText } from '../../utils/errorText'
import { notify } from '../../utils/toast'
import { AuthPage, SubmitButton } from './AuthLayout'

const Login = () => {
  const loggedIn = useAuthStore((state) => state.isLoggedIn())
  const message = useLocation().state?.message
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  if (loggedIn) return <Navigate to="/" replace />

  const handleLogin = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError(null)
    const result = await login(email, password)
    if (!result.error) notify('Logged in')
    setError(result.error)
    setBusy(false)
  }

  return (
    <AuthPage title="Welcome back">
      <p className="text-center text-secondary">Log in to continue.</p>
      {message && <p role="status" className="alert alert-success mb-0">{message}</p>}
      <form className="vstack gap-3" onSubmit={handleLogin}>
        <label className="form-label d-grid gap-1 mb-0">
          Email
          <input className="form-control" type="email" name="email" autoComplete="email" required value={email}
            onChange={(e) => setEmail(e.target.value)} />
        </label>
        <label className="form-label d-grid gap-1 mb-0">
          Password
          <input className="form-control" type="password" name="password" autoComplete="current-password" required value={password}
            onChange={(e) => setPassword(e.target.value)} />
        </label>
        {error && <p role="alert" className="alert alert-danger mb-0">{errorText(error)}</p>}
        <SubmitButton busy={busy} icon="fa-right-to-bracket">Log in</SubmitButton>
      </form>
      <p className="text-center mt-3 mb-0"><Link to="/forgot-password">Forgot your password?</Link></p>
      <p className="text-center mt-2 mb-0">Not a member yet? <Link to="/register">Register</Link></p>
    </AuthPage>
  )
}

export default Login
