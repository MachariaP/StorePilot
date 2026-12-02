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
  // Orders with a coupon show what it took off, just above the total
  const rows = totals.saved > 0 ? ROWS.toSpliced(-1, 0, ['saved', 'Discount']) : ROWS
  return (
    <section className="card shadow-sm" aria-labelledby="summary">
      <div className="card-body">
        <h2 className="h5" id="summary">{title}</h2>
        <dl className="row mb-0">
          {rows.map(([key, label]) => (
            <div className={`d-flex justify-content-between${key === 'total' ? ' border-top pt-2 fw-bold' : ''}`} key={key}>
              <dt className="fw-normal">{label}</dt>
              <dd className={`mb-1${key === 'saved' ? ' text-danger' : ''}`}>
                {key === 'saved' && '−'}{money(totals[key], currency)}
              </dd>
            </div>
          ))}
        </dl>
      </div>
    </section>
  )
}

export default CartSummary
