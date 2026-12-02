import { useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { useAuthStore } from '../../store/auth'
import { register } from '../../utils/auth'
import { errorText } from '../../utils/errorText'

const EMPTY = { fullName: '', email: '', phone: '', password: '', password2: '' }

const Register = () => {
  const loggedIn = useAuthStore((state) => state.isLoggedIn())
  const [form, setForm] = useState(EMPTY)
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  // A successful registration also logs in, which brings the user here
  if (loggedIn) return <Navigate to="/" replace />

  const change = ({ target }) => setForm((old) => ({ ...old, [target.name]: target.value }))

  const handleSubmit = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError(null)
    const result = await register(form.fullName, form.email, form.phone, form.password, form.password2)
    setError(result.error)
    setBusy(false)
  }

  return (
    <main>
      <h1>Create an account</h1>
      <form onSubmit={handleSubmit}>
        <label>
          Full name
          <input type="text" name="fullName" autoComplete="name" required value={form.fullName}
            onChange={change} />
        </label>
        <label>
          Email
          <input type="email" name="email" autoComplete="email" required value={form.email}
            onChange={change} />
        </label>
        <label>
          Mobile number
          <input type="tel" name="phone" autoComplete="tel" required value={form.phone}
            onChange={change} />
        </label>
        <label>
          Password
          <input type="password" name="password" autoComplete="new-password" required value={form.password}
            onChange={change} />
        </label>
        <label>
          Confirm password
          <input type="password" name="password2" autoComplete="new-password" required value={form.password2}
            onChange={change} />
        </label>
        {error && <p role="alert">{errorText(error)}</p>}
        <button type="submit" disabled={busy}>{busy ? 'Creating account…' : 'Register'}</button>
      </form>
      <p>Already registered? <Link to="/login">Log in</Link></p>
    </main>
  )
}

export default Register
