import dayjs from 'dayjs'
import { Link } from 'react-router-dom'
import { useCurrencyStore } from '../../store/currency'
import { money } from '../../utils/money'
import useGet from '../../utils/useGet'

export const OrderStats = ({ orders }) => {
  const count = (status) => orders.filter((order) => order.order_status === status).length
  const stats = [['Total orders', orders.length], ['Pending delivery', count('pending')], ['Fulfilled', count('fulfilled')]]
  return (
    <dl className="row g-3 mb-3">
      {stats.map(([label, value]) => (
        <div className="col-sm-4" key={label}>
          <div className="border rounded p-3 text-center">
            <dt className="small text-secondary fw-normal">{label}</dt>
            <dd className="h3 mb-0">{value}</dd>
          </div>
        </div>
      ))}
    </dl>
  )
}

export const OrderTable = ({ orders }) => {
  const currency = useCurrencyStore((state) => state.currency)
  if (orders.length === 0) return <p>No paid orders yet.</p>
  return (
    <div className="table-responsive">
      <table className="table align-middle">
        <thead>
          <tr><th>Order</th><th>Date</th><th>Payment</th><th>Status</th><th className="text-end">Total</th><th /></tr>
        </thead>
        <tbody>
          {orders.map((order) => (
            <tr key={order.oid}>
              <th scope="row" className="small">{order.oid}</th>
              <td>{dayjs(order.date).format('D MMM YYYY')}</td>
              <td className="text-capitalize">{order.payment_status}</td>
              <td className="text-capitalize">{order.order_status}</td>
              <td className="text-end">{money(order.total, currency)}</td>
              <td className="text-end text-nowrap">
                <Link className="btn btn-sm btn-outline-primary" to={`/customer/orders/${order.oid}`}>View</Link>
                <Link className="btn btn-sm btn-outline-secondary ms-1" to={`/customer/orders/${order.oid}/invoice`}>Invoice</Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

const Orders = () => {
  const orders = useGet('customer/orders/', { auth: true })

  return (
    <>
      <h1 className="h3">Orders</h1>
      {orders.loading && <p role="status">Loading your orders…</p>}
      {orders.error && <p role="alert" className="alert alert-danger">Could not load your orders.</p>}
      {orders.data && (
        <>
          <OrderStats orders={orders.data} />
          <OrderTable orders={orders.data} />
        </>
      )}
    </>
  )
}

export default Orders
