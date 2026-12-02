import { useState } from 'react'
import { Link } from 'react-router-dom'
import { send } from '../../utils/send'
import { toForm } from '../../utils/toForm'
import { notify } from '../../utils/toast'
import useGet from '../../utils/useGet'
import Loaded from '../Loaded'
import Preview from '../Preview'

export const ShopForm = ({ shop, onSaved }) => {
  const [values, setValues] = useState({ name: shop.name, mobile: shop.mobile ?? '', description: shop.description ?? '' })
  const [image, setImage] = useState(null)
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)
  const change = ({ target }) => setValues((old) => ({ ...old, [target.name]: target.value }))

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    const result = await send('patch', 'vendor/shop/', toForm(values, image), 'Could not save your shop.')
    setBusy(false)
    setError(result.error)
    if (result.error) return
    notify('Shop saved')
    onSaved?.()
  }

  return (
    <form onSubmit={submit}>
      {shop.code && <p className="mb-1">Shop ID: <strong>{shop.code}</strong> (permanent)</p>}
      {shop.verified_phone && <p>Verified number: +{shop.verified_phone}</p>}
      {!shop.active && <p className="alert alert-warning">Your shop is awaiting approval.</p>}
      {shop.active && <p><Link to={`/shop/${shop.slug}`}>View your shop page</Link></p>}
      <label className="form-label w-100">Shop picture
        <input className="form-control mt-1" type="file" accept="image/png,image/jpeg,image/gif,image/webp"
          onChange={(event) => setImage(event.target.files[0] ?? null)} />
      </label>
      <Preview file={image} />
      <label className="form-label w-100">Shop name
        <input className="form-control mt-1" name="name" maxLength="100" required value={values.name} onChange={change} />
      </label>
      <label className="form-label w-100">Shop mobile number
        <input className="form-control mt-1" name="mobile" type="tel" maxLength="100" value={values.mobile} onChange={change} />
      </label>
      <label className="form-label w-100">Description
        <textarea className="form-control mt-1" name="description" rows="4" value={values.description} onChange={change} />
      </label>
      {error && <p role="alert" className="alert alert-danger">{error}</p>}
      <button type="submit" className="btn btn-primary" disabled={busy}>{busy ? 'Saving…' : 'Save shop'}</button>
    </form>
  )
}

const ShopSettings = () => {
  const shop = useGet('vendor/shop/', { auth: true })

  return (
    <>
      <h1 className="h3 mb-3">Your shop</h1>
      <Loaded result={shop} what="your shop">{(data) => <ShopForm shop={data} onSaved={shop.reload} />}</Loaded>
    </>
  )
}

export default ShopSettings
