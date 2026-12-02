import { useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { useAuthStore } from '../../store/auth'
import { register } from '../../utils/auth'
import { errorText } from '../../utils/errorText'
import { notify } from '../../utils/toast'
import { AuthPage, SubmitButton } from './AuthLayout'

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
    if (!result.error) notify('Account created')
    setError(result.error)
    setBusy(false)
  }

  return (
    <AuthPage title="Create a buyer account">
      <form className="vstack gap-3" onSubmit={handleSubmit}>
        <label className="form-label d-grid gap-1 mb-0">
          Full name
          <input className="form-control" type="text" name="fullName" autoComplete="name" required value={form.fullName}
            onChange={change} />
        </label>
        <label className="form-label d-grid gap-1 mb-0">
          Email
          <input className="form-control" type="email" name="email" autoComplete="email" required value={form.email}
            onChange={change} />
        </label>
        <label className="form-label d-grid gap-1 mb-0">
          Mobile number
          <input className="form-control" type="tel" name="phone" autoComplete="tel" required value={form.phone}
            onChange={change} />
        </label>
        <label className="form-label d-grid gap-1 mb-0">
          Password
          <input className="form-control" type="password" name="password" autoComplete="new-password" required value={form.password}
            onChange={change} />
        </label>
        <label className="form-label d-grid gap-1 mb-0">
          Confirm password
          <input className="form-control" type="password" name="password2" autoComplete="new-password" required value={form.password2}
            onChange={change} />
        </label>
        {error && <p role="alert" className="alert alert-danger mb-0">{errorText(error)}</p>}
        <SubmitButton busy={busy} icon="fa-user-plus">Register</SubmitButton>
      </form>
      <p className="text-center mt-3 mb-0">Already registered? <Link to="/login">Log in</Link></p>
      <p className="text-center mb-0">Want to sell? <Link to="/sell">Register as a seller</Link></p>
    </AuthPage>
  )
}

export default Register
