import { useEffect, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { useCartStore } from '../../store/cart'
import useGet from '../../utils/useGet'
import { verifyPayment } from '../../utils/verifyPayment'
import { OrderView } from './Checkout'

export const SuccessView = ({ order }) => {
  const paid = order.payment_status === 'paid'
  return (
    <>
      <div className={`alert ${paid ? 'alert-success' : 'alert-warning'}`} role="status">
        <h1 className="h4">{paid ? 'Thank you, your order is paid.' : 'This order is not paid yet.'}</h1>
        <p className="mb-0">Please keep your order ID: <strong>{order.oid}</strong></p>
        {paid && <p className="mb-0">A summary is on its way to <strong>{order.email}</strong>.</p>}
      </div>
      <OrderView order={order} />
      <Link className="btn btn-secondary" to="/">Go home</Link>
    </>
  )
}

const PaidOrder = ({ orderId }) => {
  const refreshCart = useCartStore((state) => state.refresh)
  useEffect(() => {
    refreshCart() // paid items have left the cart
  }, [refreshCart])
  const order = useGet(`checkout/${encodeURIComponent(orderId)}/`, { auth: true })

  return (
    <>
      {order.loading && <p role="status">Loading your order…</p>}
      {order.error && <p role="alert" className="alert alert-danger">Your order is paid, but could not be loaded.</p>}
      {order.data && <SuccessView order={order.data} />}
    </>
  )
}

export const PaymentResult = ({ result, orderId, onRetry }) => {
  if (!result) {
    return (
      <div className="alert alert-info" role="status">
        <h1 className="h4">
          <i className="fas fa-spinner fa-spin me-2" aria-hidden="true" />Verifying your payment
        </h1>
        <p className="mb-0">Please wait, and do not reload or leave this page.</p>
      </div>
    )
  }
  if (result.status === 'paid' || result.status === 'already_paid') return <PaidOrder orderId={orderId} />
  return (
    <div className="alert alert-danger" role="alert">
      <h1 className="h4">{result.message}</h1>
      <button type="button" className="btn btn-outline-dark me-2" onClick={onRetry}>Check again</button>
      <Link className="btn btn-primary" to={`/checkout/${orderId}`}>Back to checkout</Link>
    </div>
  )
}

const PaymentSuccess = () => {
  const { orderId } = useParams()
  const [query] = useSearchParams()
  const sessionId = query.get('session_id') ?? ''
  const [result, setResult] = useState(null)
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    let current = true
    verifyPayment(orderId, sessionId).then((answer) => current && setResult(answer))
    return () => {
      current = false
    }
  }, [orderId, sessionId, attempt])

  const retry = () => {
    setResult(null)
    setAttempt((old) => old + 1)
  }

  return (
    <main className="container py-4 flex-grow-1">
      <PaymentResult result={result} orderId={orderId} onRetry={retry} />
    </main>
  )
}

export default PaymentSuccess
