import { useState } from 'react'
import { send } from '../../utils/send'
import { notify } from '../../utils/toast'

const NEW = { code: '', discount: '', expires: '', max_uses: '', active: true }

// Creates a coupon, or changes the one passed in
const CouponForm = ({ coupon, onSaved }) => {
  const [values, setValues] = useState(coupon ? { ...coupon, expires: coupon.expires ?? '', max_uses: coupon.max_uses ?? '' } : NEW)
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)
  const change = ({ target }) =>
    setValues((old) => ({ ...old, [target.name]: target.type === 'checkbox' ? target.checked : target.value }))

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    const { code, discount, active } = values
    const path = coupon ? `vendor/coupons/${coupon.id}/` : 'vendor/coupons/'
    const limits = { expires: values.expires || null, max_uses: values.max_uses ? Number(values.max_uses) : null }
    const result = await send(coupon ? 'patch' : 'post', path, { code: code.trim(), discount: Number(discount), active, ...limits })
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
      <label className="col-sm-4">Last day (optional)
        <input className="form-control mt-1" name="expires" type="date" value={values.expires} onChange={change} />
      </label>
      <label className="col-sm-3">Use limit (optional)
        <input className="form-control mt-1" name="max_uses" type="number" min="1" value={values.max_uses} onChange={change} />
      </label>
      <label className="col-sm-2 form-check ms-2 mb-2">
        <input className="form-check-input" name="active" type="checkbox" checked={values.active} onChange={change} />
        <span className="form-check-label">Active</span>
      </label>
      <div className="col-sm-2"><button type="submit" className="btn btn-primary" disabled={busy}>Save</button></div>
      <p className="form-text mb-0">Each buyer can use a coupon once.</p>
      {error && <p role="alert" className="alert alert-danger mb-0">{error}</p>}
    </form>
  )
}

export default CouponForm
