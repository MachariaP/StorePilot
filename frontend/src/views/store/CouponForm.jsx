import { useState } from 'react'
import { applyCoupon } from '../../utils/applyCoupon'
import { notify } from '../../utils/toast'

const CouponForm = ({ orderId, onApplied }) => {
  const [code, setCode] = useState('')
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError(null)
    const result = await applyCoupon(orderId, code.trim())
    setBusy(false)
    if (result.error) return setError(result.error)
    notify(result.message, result.icon)
    setCode('')
    onApplied?.()
  }

  return (
    <form className="mt-3" onSubmit={submit}>
      <label className="form-label" htmlFor="coupon">Coupon code</label>
      <div className="input-group">
        <input className="form-control" id="coupon" required value={code}
          onChange={(event) => setCode(event.target.value)} />
        <button type="submit" className="btn btn-outline-primary" disabled={busy}>
          {busy ? 'Applying…' : 'Apply'}
        </button>
      </div>
      {error && <p role="alert" className="alert alert-danger mt-2 mb-0">{error}</p>}
    </form>
  )
}

export default CouponForm
