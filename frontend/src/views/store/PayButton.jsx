import { useState } from 'react'
import { startPayment } from '../../utils/startPayment'

const PayButton = ({ orderId }) => {
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  const pay = async () => {
    setBusy(true)
    setError(null)
    const result = await startPayment(orderId)
    if (result.url) return window.location.assign(result.url) // stays busy while the browser leaves
    setError(result.error)
    setBusy(false)
  }

  return (
    <div className="mt-3">
      <button type="button" className="btn btn-primary w-100" onClick={pay} disabled={busy}>
        <i className={`fas ${busy ? 'fa-spinner fa-spin' : 'fa-credit-card'} me-2`} aria-hidden="true" />
        {busy ? 'Processing…' : 'Pay with Stripe'}
      </button>
      {error && <p role="alert" className="alert alert-danger mt-2 mb-0">{error}</p>}
    </div>
  )
}

export default PayButton
