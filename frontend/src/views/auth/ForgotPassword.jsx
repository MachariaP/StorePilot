import { useState } from 'react'
import { Link } from 'react-router-dom'
import { requestPasswordReset } from '../../utils/auth'
import { errorText } from '../../utils/errorText'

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
    <main>
      <h1>Forgot your password?</h1>
      <form onSubmit={handleSubmit}>
        <label>
          Email
          <input type="email" name="email" autoComplete="email" required value={email}
            onChange={(e) => setEmail(e.target.value)} />
        </label>
        {result.error && <p role="alert">{errorText(result.error)}</p>}
        {result.data && <p role="status">{result.data.message}</p>}
        <button type="submit" disabled={busy}>{busy ? 'Sending…' : 'Send reset link'}</button>
      </form>
      <p><Link to="/login">Back to log in</Link></p>
    </main>
  )
}

export default ForgotPassword
