import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useCountryStore } from '../../store/country'
import { useCurrencyStore } from '../../store/currency'
import { addToCart } from '../../utils/addToCart'
import { removeLine } from '../../utils/cartApi'
import { money } from '../../utils/money'
import { notify } from '../../utils/toast'

const CartLine = ({ line, onChange }) => {
  const currency = useCurrencyStore((state) => state.currency)
  const { product } = line
  const [qty, setQty] = useState(line.qty)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)
  const country = useCountryStore((state) => state.country)

  const update = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError(null)
    const choice = { size: line.size ?? '', color: line.color ?? '', qty }
    const result = await addToCart(product.id, choice, country)
    if (result.error) setError(result.error)
    else {
      notify(result.message)
      await onChange() // new line and cart totals without reloading the page
    }
    setBusy(false)
  }
  const remove = async () => {
    setBusy(true)
    setError(null)
    try {
      await removeLine(line.id)
      notify('Removed from cart')
      await onChange()
    } catch {
      setError('Could not remove this item.')
    }
    setBusy(false)
  }

  return (
    <li className="list-group-item d-flex flex-wrap gap-3 py-3">
      <img src={product.image} alt="" width="90" height="90" className="rounded" style={{ objectFit: 'cover' }} />
      <div className="flex-grow-1" style={{ flexBasis: '11rem', minWidth: 0 }}>
        <h2 className="h6 mb-1"><Link to={`/detail/${product.slug}`}>{product.title}</Link></h2>
        {line.size && <div className="small text-secondary">Size: {line.size}</div>}
        {line.color && <div className="small text-secondary">Colour: {line.color}</div>}
        <div className="small mb-2">{money(line.price, currency)} × {line.qty}</div>
        <form className="d-flex align-items-center gap-2" onSubmit={update}>
        <label className="form-label small d-flex align-items-center gap-2 mb-0">
          Quantity
          <input type="number" name="qty" className="form-control form-control-sm" style={{ width: '6rem' }}
            min="1" max={product.stock_qty} value={qty} onChange={(e) => setQty(e.target.value)} />
        </label>
          <button type="submit" className="btn btn-sm btn-primary" disabled={busy} aria-label={`Update ${product.title}`}>
            <i className={`fa-solid fa-rotate${busy ? ' fa-spin' : ''}`} aria-hidden="true" />
          </button>
        </form>
        <button type="button" className="btn btn-link btn-sm text-danger px-0" disabled={busy} onClick={remove}
          aria-label={`Remove ${product.title}`}>
          <i className="fa-solid fa-trash me-1" aria-hidden="true" />Remove
        </button>
        {error && <p role="alert" className="small text-danger mb-0 mt-1">{error}</p>}
      </div>
      <strong className="ms-auto">{money(line.subtotal, currency)}</strong>
    </li>
  )
}

export default CartLine
