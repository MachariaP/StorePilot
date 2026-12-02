import { Link, useParams } from 'react-router-dom'
import useGet from '../../utils/useGet'
import { OrderView } from './Checkout'

export const SuccessView = ({ order }) => {
  const paid = order.payment_status === 'paid'
  return (
    <>
      <div className={`alert ${paid ? 'alert-success' : 'alert-warning'}`} role="status">
        <h1 className="h4">{paid ? 'Thank you, your order is paid.' : 'This order is not paid yet.'}</h1>
        <p className="mb-0">Please keep your order ID: <strong>{order.oid}</strong></p>
      </div>
      <OrderView order={order} />
      <Link className="btn btn-secondary" to="/">Go home</Link>
    </>
  )
}

const PaymentSuccess = () => {
  const { orderId } = useParams()
  const order = useGet(`checkout/${encodeURIComponent(orderId)}/`, { auth: true })

  return (
    <main className="container py-4 flex-grow-1">
      {order.loading && <p role="status">Loading your order…</p>}
      {order.error && <p role="alert" className="alert alert-danger">Could not load your order.</p>}
      {order.data && <SuccessView order={order.data} />}
    </main>
  )
}

export default PaymentSuccess
