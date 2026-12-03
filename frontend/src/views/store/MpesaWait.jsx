import { useEffect, useState } from 'react'
import { useCurrencyStore } from '../../store/currency'
import { money } from '../../utils/money'
import { WAIT_SECONDS } from '../../utils/mpesa'

// Shown while the prompt is on the buyer's phone. The PIN is only ever typed there, never here.
const MpesaWait = ({ phone, total }) => {
  const [left, setLeft] = useState(WAIT_SECONDS)
  const currency = useCurrencyStore((state) => state.currency)
  useEffect(() => {
    const timer = setInterval(() => setLeft((old) => Math.max(old - 1, 0)), 1000)
    return () => clearInterval(timer)
  }, [])

  return (
    <div className="mpesa-wait mt-3">
      <div className="d-flex justify-content-between align-items-start gap-3">
        <div role="status">
          <h3 className="h5 mb-1">Check your phone</h3>
          <p className="small mb-2">We asked M-Pesa to send a prompt to {phone}.</p>
        </div>
        <span className="clock" aria-hidden="true">{Math.floor(left / 60)}:{String(left % 60).padStart(2, '0')}</span>
      </div>
      <ol className="small mb-2">
        <li>Unlock your phone and open the M-Pesa prompt.</li>
        <li>Check the amount{total ? ` (about ${money(total, currency)}, in whole shillings)` : ''}.</li>
        <li>Enter your M-Pesa PIN on the phone. Never type it on a website or tell anyone.</li>
      </ol>
      <p className="small text-secondary mb-0">This page updates by itself.</p>
    </div>
  )
}

export default MpesaWait
