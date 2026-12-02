import { useState } from 'react'
import { Link } from 'react-router-dom'
import { requestPasswordReset } from '../../utils/auth'
import { errorText } from '../../utils/errorText'
import { AuthPage, SubmitButton } from './AuthLayout'

const ForgotPassword = () => {
  const [email, setEmail] = useState('')
  const [result, setResult] = useState({ data: null, error: null })
  const [busy, setBusy] = useState(false)

  const handleSubmit = async (event) => {
    event.preventDefault()
    setBusy(true)
    setResult({ data: null, error: null })
    setResult(await requestPasswordReset(email))
    setBusy(false)
  }

  return (
    <AuthPage title="Forgot your password?">
      <form className="vstack gap-3" onSubmit={handleSubmit}>
        <label className="form-label d-grid gap-1 mb-0">
          Email
          <input className="form-control" type="email" name="email" autoComplete="email" required value={email}
            onChange={(e) => setEmail(e.target.value)} />
        </label>
        {result.error && <p role="alert" className="alert alert-danger mb-0">{errorText(result.error)}</p>}
        {result.data && <p role="status" className="alert alert-success mb-0">{result.data.message}</p>}
        <SubmitButton busy={busy} icon="fa-paper-plane">Send reset link</SubmitButton>
      </form>
      <p className="text-center mt-3 mb-0"><Link to="/login">Back to log in</Link></p>
    </AuthPage>
  )
}

export default ForgotPassword
