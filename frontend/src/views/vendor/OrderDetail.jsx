import { Link, useParams } from 'react-router-dom'
import { useCurrencyStore } from '../../store/currency'
import { money } from '../../utils/money'
import useGet from '../../utils/useGet'
import Loaded from '../Loaded'
import StatCards from '../StatCards'
import DeliveryForm from './DeliveryForm'

export const SaleView = ({ order }) => {
  const currency = useCurrencyStore((state) => state.currency)
  return (
    <>
      <StatCards stats={[['Goods', money(order.subtotal, currency)], ['Shipping', money(order.shipping_amount, currency)],
        ['You earn', money(order.earned, currency)]]} />
      {order.saved > 0 && <p>Your coupon discount: −{money(order.saved, currency)}</p>}
      <ul className="list-group mb-3">
        {order.items.map((item) => (
          <li className="list-group-item d-flex justify-content-between gap-3" key={item.id}>
            <span>{item.title} × {item.qty} <span className="small text-secondary">{[item.size, item.color].filter(Boolean).join(', ')}</span></span>
            <strong>{money(item.subtotal, currency)}</strong>
          </li>
        ))}
      </ul>
      <h2 className="h5">Deliver to</h2>
      <address>
        {order.full_name}<br />{order.mobile} · {order.email}<br />
        {[order.address, order.city, order.state, order.country].filter(Boolean).join(', ')}
      </address>
    </>
  )
}

const OrderDetail = () => {
  const { orderId } = useParams()
  const order = useGet(`vendor/orders/${encodeURIComponent(orderId)}/`, { auth: true })

  return (
    <>
      <p><Link to="/vendor/orders">← All orders</Link></p>
      <h1 className="h3 mb-3">Order {orderId}</h1>
      <Loaded result={order} what="the order">
        {(data) => (
          <>
            <SaleView order={data} />
            <DeliveryForm order={data} onSaved={order.reload} />
          </>
        )}
      </Loaded>
    </>
  )
}

export default OrderDetail
