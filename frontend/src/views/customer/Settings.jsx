import { useState } from 'react'
import { useOutletContext } from 'react-router-dom'
import { notify } from '../../utils/toast'
import { updateProfile } from '../../utils/updateProfile'
import PasswordForm from './PasswordForm'
import Preview from '../Preview'

const FIELDS = [
  ['full_name', 'Full name', 'name'], ['address', 'Address', 'street-address'], ['city', 'City or town', 'address-level2'],
  ['state', 'County or state', 'address-level1'], ['country', 'Country', 'country-name'],
]

export const SettingsForm = ({ profile, onSaved }) => {
  const [values, setValues] = useState(() => Object.fromEntries(FIELDS.map(([name]) => [name, profile[name] ?? ''])))
  const [image, setImage] = useState(null)
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)
  const change = ({ target }) => setValues((old) => ({ ...old, [target.name]: target.value }))

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError(null)
    const result = await updateProfile(values, image)
    setBusy(false)
    if (result.error) return setError(result.error)
    notify('Profile saved')
    onSaved?.()
  }

  return (
    <form onSubmit={submit}>
      <label className="form-label w-100">
        Profile picture
        <input className="form-control mt-1" type="file" accept="image/png,image/jpeg,image/gif,image/webp"
          onChange={(event) => setImage(event.target.files[0] ?? null)} />
      </label>
      <Preview file={image} />
      {FIELDS.map(([name, label, autoComplete]) => (
        <label className="form-label w-100" key={name}>
          {label}
          <input className="form-control mt-1" name={name} autoComplete={autoComplete} maxLength="100"
            required={name === 'full_name'} value={values[name]} onChange={change} />
        </label>
      ))}
      <dl className="row small">
        <dt className="col-sm-3">Email</dt><dd className="col-sm-9">{profile.user.email}</dd>
        <dt className="col-sm-3">Mobile</dt><dd className="col-sm-9">{profile.user.phone || '—'}</dd>
      </dl>
      {error && <p role="alert" className="alert alert-danger">{error}</p>}
      <button type="submit" className="btn btn-primary" disabled={busy}>{busy ? 'Saving…' : 'Save changes'}</button>
    </form>
  )
}

const Settings = () => {
  const profile = useOutletContext()

  return (
    <>
      <h1 className="h3 mb-3">Settings</h1>
      {profile.loading && <p role="status">Loading your profile…</p>}
      {profile.data && <SettingsForm profile={profile.data} onSaved={profile.reload} />}
      <PasswordForm />
    </>
  )
}

export default Settings
