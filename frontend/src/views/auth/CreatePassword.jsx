import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { changePassword } from '../../utils/auth'
import { errorText } from '../../utils/errorText'
import { AuthPage, SubmitButton } from './AuthLayout'

const CreatePassword = () => {
  const [params] = useSearchParams()
  const navigate = useNavigate()
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  const handleSubmit = async (event) => {
    event.preventDefault()
    if (password !== confirm) return setError('Passwords do not match.')
    setBusy(true)
    setError(null)
    const result = await changePassword(params.get('uidb64'), params.get('token'), password)
    setBusy(false)
    if (result.error) return setError(result.error)
    navigate('/login', { replace: true, state: { message: result.data.message } })
  }

  return (
    <AuthPage title="Create a new password">
      <form className="vstack gap-3" onSubmit={handleSubmit}>
        <label className="form-label d-grid gap-1 mb-0">
          New password
          <input className="form-control" type="password" name="password" autoComplete="new-password" required value={password}
            onChange={(e) => setPassword(e.target.value)} />
        </label>
        <label className="form-label d-grid gap-1 mb-0">
          Confirm new password
          <input className="form-control" type="password" name="confirm" autoComplete="new-password" required value={confirm}
            onChange={(e) => setConfirm(e.target.value)} />
        </label>
        {error && <p role="alert" className="alert alert-danger mb-0">{errorText(error)}</p>}
        <SubmitButton busy={busy} icon="fa-circle-check">Save new password</SubmitButton>
      </form>
      <p className="text-center mt-3 mb-0"><Link to="/forgot-password">Request a new link</Link></p>
    </AuthPage>
  )
}

export default CreatePassword
