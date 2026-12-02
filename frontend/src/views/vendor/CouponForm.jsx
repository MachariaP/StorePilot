import { useState } from 'react'
import { send } from '../../utils/send'
import { notify } from '../../utils/toast'

const NEW = { code: '', discount: '', active: true }

// Creates a coupon, or changes the one passed in
const CouponForm = ({ coupon, onSaved }) => {
  const [values, setValues] = useState(coupon ?? NEW)
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)
  const change = ({ target }) =>
    setValues((old) => ({ ...old, [target.name]: target.type === 'checkbox' ? target.checked : target.value }))

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    const { code, discount, active } = values
    const path = coupon ? `vendor/coupons/${coupon.id}/` : 'vendor/coupons/'
    const result = await send(coupon ? 'patch' : 'post', path, { code: code.trim(), discount: Number(discount), active })
    setBusy(false)
    setError(result.error)
    if (result.error) return
    notify('Coupon saved')
    if (!coupon) setValues(NEW)
    onSaved?.()
  }

  return (
    <form className="row g-2 align-items-end mb-3" onSubmit={submit}>
      <label className="col-sm-4">Code
        <input className="form-control mt-1" name="code" maxLength="50" required value={values.code} onChange={change} />
      </label>
      <label className="col-sm-3">Percent off
        <input className="form-control mt-1" name="discount" type="number" min="1" max="100" required
          value={values.discount} onChange={change} />
      </label>
      <label className="col-sm-2 form-check ms-2 mb-2">
        <input className="form-check-input" name="active" type="checkbox" checked={values.active} onChange={change} />
        <span className="form-check-label">Active</span>
      </label>
      <div className="col-sm-2"><button type="submit" className="btn btn-primary" disabled={busy}>Save</button></div>
      {error && <p role="alert" className="alert alert-danger mb-0">{error}</p>}
    </form>
  )
}

export default CouponForm
