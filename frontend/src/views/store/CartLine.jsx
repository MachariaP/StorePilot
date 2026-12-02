import { Link } from 'react-router-dom'
import { useCurrencyStore } from '../../store/currency'
import { money } from '../../utils/money'

const CartLine = ({ line }) => {
  const currency = useCurrencyStore((state) => state.currency)
  const { product } = line
  return (
    <li className="list-group-item d-flex gap-3 py-3">
      <img src={product.image} alt="" width="90" height="90" className="rounded" style={{ objectFit: 'cover' }} />
      <div className="flex-grow-1">
        <h2 className="h6 mb-1"><Link to={`/detail/${product.slug}`}>{product.title}</Link></h2>
        {line.size && <div className="small text-secondary">Size: {line.size}</div>}
        {line.color && <div className="small text-secondary">Colour: {line.color}</div>}
        <div className="small">{money(line.price, currency)} × {line.qty}</div>
      </div>
      <strong>{money(line.subtotal, currency)}</strong>
    </li>
  )
}

export default CartLine
