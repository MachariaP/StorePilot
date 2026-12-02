import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { changePassword } from '../../utils/auth'
import { errorText } from '../../utils/errorText'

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
    <main>
      <h1>Create a new password</h1>
      <form onSubmit={handleSubmit}>
        <label>
          New password
          <input type="password" name="password" autoComplete="new-password" required value={password}
            onChange={(e) => setPassword(e.target.value)} />
        </label>
        <label>
          Confirm new password
          <input type="password" name="confirm" autoComplete="new-password" required value={confirm}
            onChange={(e) => setConfirm(e.target.value)} />
        </label>
        {error && <p role="alert">{errorText(error)}</p>}
        <button type="submit" disabled={busy}>{busy ? 'Saving…' : 'Save new password'}</button>
      </form>
      <p><Link to="/forgot-password">Request a new link</Link></p>
    </main>
  )
}

export default CreatePassword
