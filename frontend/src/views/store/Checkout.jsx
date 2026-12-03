import { Link, useParams } from 'react-router-dom'
import { useCurrencyStore } from '../../store/currency'
import { money } from '../../utils/money'
import useGet from '../../utils/useGet'
import CartSummary from './CartSummary'
import CouponForm from './CouponForm'
import MpesaForm from './MpesaForm'
import PayButton from './PayButton'
import Steps, { StepTitle } from './Steps'
import TotalBar from './TotalBar'
import usePageMeta from '../../utils/usePageMeta'

const DETAILS = [
  ['full_name', 'Full name'], ['email', 'Email'], ['mobile', 'Mobile number'],
  ['address', 'Address'], ['city', 'City or town'], ['state', 'County or state'], ['country', 'Country'],
]

export const OrderView = ({ order, onChange }) => {
  const currency = useCurrencyStore((state) => state.currency)
  return (
    <div className="row g-4">
      <div className="col-lg-8">
        <StepTitle number="1">Items</StepTitle>
        <ul className="list-group mb-4">
          {order.items.map((item) => (
            <li className="list-group-item d-flex justify-content-between gap-3" key={item.id}>
              <div>
                <div>{item.product.title} × {item.qty}</div>
                <div className="small text-secondary">{[item.size, item.color].filter(Boolean).join(', ')}</div>
                {order.payment_status === 'paid' && item.delivery_status && (
                  <div className="small">
                    <span className="text-capitalize">{item.delivery_status}</span>
                    {item.courier && ` · ${item.courier}`}
                    {item.tracking_number && ` · tracking ${item.tracking_number}`}
                  </div>
                )}
              </div>
              <strong>{money(item.subtotal, currency)}</strong>
            </li>
          ))}
        </ul>
        <StepTitle number="2">Delivery details</StepTitle>
        <dl className="row">
          {DETAILS.map(([key, label]) => (
            <div className="col-md-6" key={key}>
              <dt className="small text-secondary fw-normal">{label}</dt>
              <dd>{order[key]}</dd>
            </div>
          ))}
        </dl>
        {order.payment_status !== 'paid' && <Link to="/cart">Change the cart or these details</Link>}
      </div>
      <div className="col-lg-4">
        <div className="stays-visible">
          <CartSummary totals={order} title="Order summary" />
          {order.payment_status === 'pending' && (
            <section id="pay" className="mt-3" aria-label="Payment">
              <StepTitle number="3">Pay</StepTitle>
              <CouponForm orderId={order.oid} onApplied={onChange} />
              <MpesaForm orderId={order.oid} mobile={order.mobile} total={order.total} onPaid={onChange} />
              <PayButton orderId={order.oid} />
            </section>
          )}
          {order.payment_status === 'paid' && <p className="alert alert-success mt-3">This order is paid.</p>}
          {order.payment_status === 'refunded' && <p className="alert alert-secondary mt-3">This order was cancelled and refunded.</p>}
        </div>
      </div>
      {order.payment_status === 'pending' && <TotalBar total={order.total} href="#pay" action="Pay" />}
    </div>
  )
}

const Checkout = () => {
  const { orderId } = useParams()
  usePageMeta('Checkout')
  const order = useGet(`checkout/${encodeURIComponent(orderId)}/`, { auth: true })

  return (
    <main className="container py-4 flex-grow-1">
      <h1 className="h3 mb-1">Checkout</h1>
      <p className="text-secondary">Order {orderId}</p>
      {order.data && <Steps current={order.data.payment_status === 'pending' ? 2 : 3} />}
      {order.loading && <p role="status">Loading your order…</p>}
      {order.error && (
        <p role="alert" className="alert alert-danger">
          {order.error.response?.status === 404
            ? 'We could not find this order. If you placed it while signed in, log in first.'
            : 'Could not load your order.'}
        </p>
      )}
      {order.data && <OrderView order={order.data} onChange={order.reload} />}
    </main>
  )
}

export default Checkout
