import { Link, useParams } from 'react-router-dom'
import useGet from '../../utils/useGet'
import { OrderView } from '../store/Checkout'

const OrderDetail = () => {
  const { orderId } = useParams()
  const order = useGet(`customer/orders/${encodeURIComponent(orderId)}/`, { auth: true })

  return (
    <>
      <p><Link to="/customer/orders">← All orders</Link></p>
      <h1 className="h3">Order {orderId}</h1>
      {order.loading && <p role="status">Loading the order…</p>}
      {order.error && <p role="alert" className="alert alert-danger">Could not load this order.</p>}
      {order.data && (
        <>
          <p>Delivery status: <strong className="text-capitalize">{order.data.order_status}</strong></p>
          <OrderView order={order.data} />
        </>
      )}
    </>
  )
}

export default OrderDetail
