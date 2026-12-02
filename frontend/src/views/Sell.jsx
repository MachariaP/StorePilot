import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/auth'
import { setAuthUser } from '../utils/auth'
import { send } from '../utils/send'
import { notify } from '../utils/toast'
import usePageMeta from '../utils/usePageMeta'

const ShopRequest = () => {
  const navigate = useNavigate()
  const [values, setValues] = useState({ name: '', mobile: '', description: '' })
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)
  const change = ({ target }) => setValues((old) => ({ ...old, [target.name]: target.value }))

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    const result = await send('post', 'vendor/register/', values, 'Could not create your shop.')
    setBusy(false)
    setError(result.error)
    if (result.error) return
    setAuthUser(result.data.access, result.data.refresh) // the new tokens say you have a shop
    notify('Shop created')
    navigate('/vendor/dashboard')
  }

  return (
    <form onSubmit={submit}>
      <label className="form-label w-100">Shop name
        <input className="form-control mt-1" name="name" maxLength="100" required value={values.name} onChange={change} />
      </label>
      <label className="form-label w-100">Shop mobile number
        <input className="form-control mt-1" name="mobile" type="tel" maxLength="100" required value={values.mobile} onChange={change} />
      </label>
      <label className="form-label w-100">What will you sell?
        <textarea className="form-control mt-1" name="description" rows="4" required value={values.description} onChange={change} />
      </label>
      {error && <p role="alert" className="alert alert-danger">{error}</p>}
      <button type="submit" className="btn btn-primary" disabled={busy}>{busy ? 'Sending…' : 'Open my shop'}</button>
    </form>
  )
}

const Sell = () => {
  const loggedIn = useAuthStore((state) => state.isLoggedIn())
  const hasShop = useAuthStore((state) => state.allUserData?.vendor_id > 0)
  usePageMeta('Sell on StorePilot', 'Open a shop on StorePilot and sell to buyers across Kenya.')

  return (
    <main className="container py-5 flex-grow-1" style={{ maxWidth: '40rem' }}>
      <h1 className="h2">Sell on StorePilot</h1>
      <p>Open a shop, then prepare your products. They go on sale once we approve the shop.</p>
      {!loggedIn && <p><Link to="/register">Create an account</Link> or <Link to="/login">log in</Link> to open a shop.</p>}
      {loggedIn && hasShop && <p><Link className="btn btn-primary" to="/vendor/dashboard">Go to your shop</Link></p>}
      {loggedIn && !hasShop && <ShopRequest />}
    </main>
  )
}

export default Sell
