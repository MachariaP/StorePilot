import { useState } from 'react'
import { send } from '../../utils/send'
import { notify } from '../../utils/toast'

const RefundBox = ({ order, onSent }) => {
  const [reason, setReason] = useState('')
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)
  const latest = order.refund

  if (order.payment_status !== 'paid') return null
  if (latest?.status === 'requested') return <p className="alert alert-info mt-3">Your cancellation or return request is being reviewed.</p>

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    const result = await send('post', `customer/orders/${order.oid}/refund/`, { reason }, 'Could not send your request.')
    setBusy(false)
    setError(result.error)
    if (result.error) return
    notify('Request sent')
    onSent?.()
  }

  return (
    <details className="mt-4">
      <summary>Cancel or return this order</summary>
      {latest?.status === 'rejected' && <p className="alert alert-warning mt-2">An earlier request was declined: {latest.response}</p>}
      <form className="mt-2" onSubmit={submit}>
        <label className="form-label w-100">What is wrong, or why are you cancelling?
          <textarea className="form-control mt-1" rows="3" maxLength="1000" required value={reason}
            onChange={(event) => setReason(event.target.value)} />
        </label>
        {error && <p role="alert" className="alert alert-danger">{error}</p>}
        <button type="submit" className="btn btn-outline-danger" disabled={busy}>Send request</button>
      </form>
    </details>
  )
}

export default RefundBox
