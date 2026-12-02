import dayjs from 'dayjs'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useCurrencyStore } from '../../store/currency'
import { money } from '../../utils/money'
import useGet from '../../utils/useGet'
import Loaded from '../Loaded'

export const SalesTable = ({ orders }) => {
  const currency = useCurrencyStore((state) => state.currency)
  if (orders.length === 0) return <p>No orders here.</p>
  return (
    <div className="table-responsive">
      <table className="table align-middle">
        <thead><tr><th>Order</th><th>Date</th><th>Buyer</th><th>Status</th><th className="text-end">You earn</th></tr></thead>
        <tbody>
          {orders.map((order) => (
            <tr key={order.oid}>
              <th scope="row" className="small"><Link to={`/vendor/orders/${order.oid}`}>{order.oid}</Link></th>
              <td>{dayjs(order.date).format('D MMM YYYY')}</td>
              <td>{order.full_name}</td>
              <td className="text-capitalize">{order.order_status}</td>
              <td className="text-end">{money(order.earned, currency)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

const Orders = () => {
  const orders = useGet('vendor/orders/', { auth: true })
  const [status, setStatus] = useState('')

  return (
    <>
      <h1 className="h3 mb-3">Orders</h1>
      <select className="form-select w-auto mb-3" aria-label="Filter by delivery status" value={status}
        onChange={(event) => setStatus(event.target.value)}>
        <option value="">All</option>
        <option value="pending">Pending</option>
        <option value="fulfilled">Fulfilled</option>
        <option value="cancelled">Cancelled</option>
      </select>
      <Loaded result={orders} what="your orders">
        {(data) => <SalesTable orders={data.filter((order) => !status || order.order_status === status)} />}
      </Loaded>
    </>
  )
}

export default Orders
