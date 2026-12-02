import { useState } from 'react'
import { Link, Navigate, useLocation } from 'react-router-dom'
import { useAuthStore } from '../../store/auth'
import { login } from '../../utils/auth'
import { errorText } from '../../utils/errorText'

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
    setError(result.error)
    setBusy(false)
  }

  return (
    <main>
      <h1>Welcome back</h1>
      <p>Log in to continue.</p>
      {message && <p role="status">{message}</p>}
      <form onSubmit={handleLogin}>
        <label>
          Email
          <input type="email" name="email" autoComplete="email" required value={email}
            onChange={(e) => setEmail(e.target.value)} />
        </label>
        <label>
          Password
          <input type="password" name="password" autoComplete="current-password" required value={password}
            onChange={(e) => setPassword(e.target.value)} />
        </label>
        {error && <p role="alert">{errorText(error)}</p>}
        <button type="submit" disabled={busy}>{busy ? 'Logging in…' : 'Log in'}</button>
      </form>
      <p><Link to="/forgot-password">Forgot your password?</Link></p>
    </main>
  )
}

export default Login
