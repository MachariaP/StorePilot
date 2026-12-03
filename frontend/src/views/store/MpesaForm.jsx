import { useRef, useState } from 'react'
import { useCartStore } from '../../store/cart'
import { checkMpesa, payWithMpesa } from '../../utils/mpesa'
import { notify } from '../../utils/toast'
import MpesaWait from './MpesaWait'

const OUTCOMES = {
  failed: 'The payment did not go through. You can send the prompt again.',
  pending: 'No confirmation yet. If you entered your PIN, wait a minute and check again.',
}

const MpesaForm = ({ orderId, mobile = '', total, onPaid }) => {
  const [phone, setPhone] = useState(mobile)
  const [outcome, setOutcome] = useState(null) // { status, error } of the last try
  const [busy, setBusy] = useState(null) // 'prompt' or 'check'
  const field = useRef(null)

  const finish = (status, error = null) => {
    setBusy(null)
    if (status === 'paid') {
      notify('Payment received')
      useCartStore.getState().refresh() // paid items have left the cart
      return onPaid?.()
    }
    setOutcome({ status, error })
  }

  const submit = async (event) => {
    event.preventDefault()
    setBusy('prompt')
    setOutcome(null)
    const { status, error } = await payWithMpesa(orderId, phone.replaceAll(' ', ''))
    finish(status, error)
  }

  const check = async () => {
    setBusy('check')
    finish(await checkMpesa(orderId))
  }

  return (
    <form className="mt-3" onSubmit={submit}>
      <label className="form-label" htmlFor="mpesa-phone">M-Pesa phone number</label>
      <input ref={field} className="form-control mb-2" id="mpesa-phone" type="tel" autoComplete="tel" required
        disabled={busy === 'prompt'} value={phone} onChange={(event) => setPhone(event.target.value)} />
      <button type="submit" className="btn btn-success w-100" disabled={Boolean(busy)}>
        <i className={`fas ${busy === 'prompt' ? 'fa-spinner fa-spin' : 'fa-mobile-screen'} me-2`} aria-hidden="true" />
        {busy === 'prompt' ? 'Waiting for your phone…' : outcome?.status ? 'Send the prompt again' : 'Pay with M-Pesa'}
      </button>
      {busy === 'prompt' && <MpesaWait phone={phone} total={total} />}
      {outcome && (
        <div role="alert" className="alert alert-warning mt-2 mb-0">
          <p className="mb-2">{outcome.error ?? OUTCOMES[outcome.status]}</p>
          {outcome.status === 'pending' && (
            <button type="button" className="btn btn-sm btn-primary me-2" disabled={Boolean(busy)} onClick={check}>
              {busy === 'check' ? 'Checking…' : 'Check again'}
            </button>
          )}
          <button type="button" className="btn btn-sm btn-outline-primary" onClick={() => field.current.select()}>Change number</button>
        </div>
      )}
    </form>
  )
}

export default MpesaForm
