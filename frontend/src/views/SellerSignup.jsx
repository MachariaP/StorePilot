import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { setAuthUser } from '../utils/auth'
import { send } from '../utils/send'
import { toForm } from '../utils/toForm'
import { notify } from '../utils/toast'
import Preview from './Preview'

const askForCode = (phone) => send('post', 'vendor/register/code/', { phone }, 'Could not send the code.')

// Step 2: the code, a seller account for visitors, and the shop
export const ShopSignup = ({ phone, loggedIn, onBack }) => {
  const navigate = useNavigate()
  const [values, setValues] = useState({ code: '', name: '', description: '', mobile: '',
    ...(loggedIn ? {} : { full_name: '', email: '', password: '', password2: '' }) })
  const [image, setImage] = useState(null)
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)
  const field = (name, props) => ({ className: 'form-control mt-1', name, value: values[name], required: true,
    onChange: ({ target }) => setValues((old) => ({ ...old, [name]: target.value })), ...props })

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    const result = await send('post', 'vendor/register/', toForm({ ...values, phone }, image), 'Could not create your shop.')
    setBusy(false)
    setError(result.error)
    if (result.error) return
    // The server set fresh cookies for the new account and shop; reload the session from them.
    await setAuthUser()
    notify('Shop created')
    navigate('/vendor/dashboard')
  }

  const resend = async () => {
    setBusy(true)
    const result = await askForCode(phone)
    setBusy(false)
    setError(result.error)
    if (!result.error) notify('Code sent')
  }

  return (
    <form onSubmit={submit}>
      <p>We sent a 6 digit code to {phone}. It lasts 10 minutes.</p>
      <label className="form-label w-100">Code from the text message
        <input {...field('code', { inputMode: 'numeric', autoComplete: 'one-time-code', pattern: '\\d{6}', maxLength: 6 })} />
      </label>
      <p>
        <button type="button" className="btn btn-link p-0 me-3" disabled={busy} onClick={resend}>Send a new code</button>
        <button type="button" className="btn btn-link p-0" onClick={onBack}>Change number</button>
      </p>
      {!loggedIn && (
        <fieldset>
          <legend className="h5">Your seller account</legend>
          <label className="form-label w-100">Full name
            <input {...field('full_name', { autoComplete: 'name' })} />
          </label>
          <label className="form-label w-100">Email
            <input {...field('email', { type: 'email', autoComplete: 'email' })} />
          </label>
          <label className="form-label w-100">Password
            <input {...field('password', { type: 'password', autoComplete: 'new-password' })} />
          </label>
          <label className="form-label w-100">Confirm password
            <input {...field('password2', { type: 'password', autoComplete: 'new-password' })} />
          </label>
        </fieldset>
      )}
      <fieldset>
        <legend className="h5">Your shop</legend>
        <p className="text-secondary">You can change these later. We also give your shop a permanent Shop ID.</p>
        <label className="form-label w-100">Shop name
          <input {...field('name', { maxLength: 100 })} />
        </label>
        <label className="form-label w-100">What will you sell?
          <textarea {...field('description', { rows: 4 })} />
        </label>
        <label className="form-label w-100">Number buyers can call (optional, otherwise your verified number)
          <input {...field('mobile', { type: 'tel', maxLength: 100, required: false })} />
        </label>
        <label className="form-label w-100">Shop picture (optional)
          <input className="form-control mt-1" type="file" accept="image/png,image/jpeg,image/gif,image/webp"
            onChange={(event) => setImage(event.target.files[0] ?? null)} />
        </label>
        <Preview file={image} />
      </fieldset>
      {error && <p role="alert" className="alert alert-danger">{error}</p>}
      <button type="submit" className="btn btn-primary" disabled={busy}>{busy ? 'Please wait…' : 'Open my shop'}</button>
    </form>
  )
}

// Step 1: prove the phone number
const SellerSignup = ({ loggedIn }) => {
  const [phone, setPhone] = useState('')
  const [sent, setSent] = useState(false)
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    const result = await askForCode(phone)
    setBusy(false)
    setError(result.error)
    if (!result.error) setSent(true)
  }

  if (sent) return <ShopSignup phone={phone} loggedIn={loggedIn} onBack={() => setSent(false)} />

  return (
    <form onSubmit={submit}>
      <label className="form-label w-100">Your mobile number
        <input className="form-control mt-1" name="phone" type="tel" autoComplete="tel" placeholder="0712345678" required
          value={phone} onChange={(event) => setPhone(event.target.value)} />
      </label>
      <p className="text-secondary">We text a code to this number. It identifies you as the shop’s owner.</p>
      {error && <p role="alert" className="alert alert-danger">{error}</p>}
      <button type="submit" className="btn btn-primary" disabled={busy}>{busy ? 'Sending…' : 'Send code'}</button>
      {!loggedIn && <p className="mt-3">Already have an account? <Link to="/login">Log in</Link> first to add a shop to it.</p>}
    </form>
  )
}

export default SellerSignup
