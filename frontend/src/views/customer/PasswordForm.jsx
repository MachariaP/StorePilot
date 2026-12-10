import { useState } from 'react'
import { setAuthUser } from '../../utils/auth'
import { send } from '../../utils/send'
import { notify } from '../../utils/toast'

const EMPTY = { old_password: '', new_password: '', repeat: '' }
const FIELDS = [['old_password', 'Current password', 'current-password'], ['new_password', 'New password', 'new-password'],
  ['repeat', 'New password again', 'new-password']]

const PasswordForm = () => {
  const [values, setValues] = useState(EMPTY)
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)
  const change = ({ target }) => setValues((old) => ({ ...old, [target.name]: target.value }))

  const submit = async (event) => {
    event.preventDefault()
    if (values.new_password !== values.repeat) return setError('The new passwords do not match.')
    setBusy(true)
    const { old_password, new_password } = values
    const result = await send('post', 'user/password/', { old_password, new_password }, 'Could not change your password.')
    setBusy(false)
    setError(result.error)
    if (result.error) return
    // The server cleared the old cookies; refresh the session (which may now be signed out).
    await setAuthUser()
    setValues(EMPTY)
    notify('Password changed')
  }

  return (
    <form className="mt-5" onSubmit={submit}>
      <h2 className="h5">Change password</h2>
      {FIELDS.map(([name, label, autoComplete]) => (
        <label className="form-label w-100" key={name}>{label}
          <input className="form-control mt-1" type="password" name={name} autoComplete={autoComplete} required
            value={values[name]} onChange={change} />
        </label>
      ))}
      {error && <p role="alert" className="alert alert-danger">{error}</p>}
      <button type="submit" className="btn btn-outline-primary" disabled={busy}>{busy ? 'Changing…' : 'Change password'}</button>
    </form>
  )
}

export default PasswordForm
