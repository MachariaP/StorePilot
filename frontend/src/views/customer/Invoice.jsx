import dayjs from 'dayjs'
import { Link, useParams } from 'react-router-dom'
import { money } from '../../utils/money'
import useGet from '../../utils/useGet'

const AMOUNTS = [['subtotal', 'Subtotal'], ['shipping_amount', 'Shipping'], ['tax_fee', 'Tax'], ['service_fee', 'Service fee']]

// Always in shillings: that is what was charged
export const InvoiceView = ({ order }) => (
  <article className="border rounded p-4">
    <h1 className="h4">Invoice {order.oid}</h1>
    <p className="text-secondary">{dayjs(order.date).format('D MMMM YYYY')} · StorePilot</p>
    <address>
      <strong>{order.full_name}</strong><br />{order.email}<br />{order.mobile}<br />
      {[order.address, order.city, order.state, order.country].filter(Boolean).join(', ')}
    </address>
    <table className="table">
      <thead><tr><th>Item</th><th className="text-end">Price</th><th className="text-end">Qty</th><th className="text-end">Subtotal</th></tr></thead>
      <tbody>
        {order.items.map((item) => (
          <tr key={item.id}>
            <td>{item.product.title}</td><td className="text-end">{money(item.price)}</td>
            <td className="text-end">{item.qty}</td><td className="text-end">{money(item.subtotal)}</td>
          </tr>
        ))}
      </tbody>
      <tfoot>
        {AMOUNTS.map(([key, label]) => (
          <tr key={key}><td colSpan="3">{label}</td><td className="text-end">{money(order[key])}</td></tr>
        ))}
        {order.saved > 0 && <tr><td colSpan="3">Discount</td><td className="text-end">−{money(order.saved)}</td></tr>}
        <tr><th colSpan="3">Total paid</th><th className="text-end">{money(order.total)}</th></tr>
      </tfoot>
    </table>
  </article>
)

const Invoice = () => {
  const { orderId } = useParams()
  const order = useGet(`customer/orders/${encodeURIComponent(orderId)}/`, { auth: true })

  return (
    <>
      <p className="d-print-none"><Link to="/customer/orders">← All orders</Link></p>
      {order.loading && <p role="status">Loading the invoice…</p>}
      {order.error && <p role="alert" className="alert alert-danger">Could not load this invoice.</p>}
      {order.data && (
        <>
          <InvoiceView order={order.data} />
          <button type="button" className="btn btn-primary mt-3 d-print-none" onClick={() => window.print()}>
            Print or save as PDF
          </button>
        </>
      )}
    </>
  )
}

export default Invoice
