import { useState } from 'react'
import { useCartStore } from '../../store/cart'
import { payWithMpesa } from '../../utils/mpesa'
import { notify } from '../../utils/toast'

const OUTCOMES = {
  failed: 'The payment did not go through. You can try again.',
  pending: 'No confirmation yet. If you entered your PIN, wait a minute and press the button again.',
}

const MpesaForm = ({ orderId, mobile = '', onPaid }) => {
  const [phone, setPhone] = useState(mobile)
  const [message, setMessage] = useState(null)
  const [busy, setBusy] = useState(false)

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    setMessage(null)
    const { status, error } = await payWithMpesa(orderId, phone.replaceAll(' ', ''))
    setBusy(false)
    if (status === 'paid') {
      notify('Payment received')
      useCartStore.getState().refresh() // paid items have left the cart
      return onPaid?.()
    }
    setMessage(error ?? OUTCOMES[status])
  }

  return (
    <form className="mt-3" onSubmit={submit}>
      <label className="form-label" htmlFor="mpesa-phone">M-Pesa phone number</label>
      <input className="form-control mb-2" id="mpesa-phone" type="tel" autoComplete="tel" required
        value={phone} onChange={(event) => setPhone(event.target.value)} />
      <button type="submit" className="btn btn-success w-100" disabled={busy}>
        <i className={`fas ${busy ? 'fa-spinner fa-spin' : 'fa-mobile-screen'} me-2`} aria-hidden="true" />
        {busy ? 'Waiting for your phone…' : 'Pay with M-Pesa'}
      </button>
      {busy && <p role="status" className="small mt-2 mb-0">Enter your M-Pesa PIN on your phone.</p>}
      {message && <p role="alert" className="alert alert-warning mt-2 mb-0">{message}</p>}
    </form>
  )
}

export default MpesaForm
