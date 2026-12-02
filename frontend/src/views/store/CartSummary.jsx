import { useCurrencyStore } from '../../store/currency'
import { money } from '../../utils/money'

const ROWS = [
  ['subtotal', 'Subtotal'],
  ['shipping_amount', 'Shipping'],
  ['tax_fee', 'Tax'],
  ['service_fee', 'Service fee'],
  ['total', 'Total'],
]

const CartSummary = ({ totals, title = 'Cart summary' }) => {
  const currency = useCurrencyStore((state) => state.currency)
  return (
    <section className="card shadow-sm" aria-labelledby="summary">
      <div className="card-body">
        <h2 className="h5" id="summary">{title}</h2>
        <dl className="row mb-0">
          {ROWS.map(([key, label]) => (
            <div className={`d-flex justify-content-between${key === 'total' ? ' border-top pt-2 fw-bold' : ''}`} key={key}>
              <dt className="fw-normal">{label}</dt>
              <dd className="mb-1">{money(totals[key], currency)}</dd>
            </div>
          ))}
        </dl>
      </div>
    </section>
  )
}

export default CartSummary
