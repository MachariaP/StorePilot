import { Link } from 'react-router-dom'
import { useCurrencyStore } from '../../store/currency'
import { money } from '../../utils/money'

export const Price = ({ product }) => {
  const currency = useCurrencyStore((state) => state.currency)
  return (
    <p className="mb-0">
      <strong>{money(product.price, currency)}</strong>
      {Number(product.old_price) > Number(product.price) && (
        <s className="text-secondary ms-2">{money(product.old_price, currency)}</s>
      )}
    </p>
  )
}

const ProductCard = ({ product }) => {
  const to = `/detail/${product.slug}`
  return (
    <div className="card h-100 shadow-sm text-center">
      <Link to={to} tabIndex={-1} aria-hidden="true">
        <img src={product.image} alt="" className="card-img-top" style={{ height: 250, objectFit: 'cover' }} />
      </Link>
      <div className="card-body">
        <h2 className="h6"><Link to={to}>{product.title}</Link></h2>
        {product.category && <p className="text-secondary small mb-1">{product.category.title}</p>}
        <Price product={product} />
      </div>
    </div>
  )
}

export default ProductCard
