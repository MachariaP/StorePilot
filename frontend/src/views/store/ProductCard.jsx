import { Link } from 'react-router-dom'
import { useCurrencyStore } from '../../store/currency'
import { discount } from '../../utils/discount'
import { money } from '../../utils/money'
import Stars from '../Stars'
import AddToCart from './AddToCart'
import WishlistButton from './WishlistButton'

const NO_CHOICE = { size: '', color: '', qty: 1 }

export const Price = ({ product }) => {
  const currency = useCurrencyStore((state) => state.currency)
  return (
    <p className="mb-0 price">
      <strong className="fs-5">{money(product.price, currency)}</strong>
      {Number(product.old_price) > Number(product.price) && (
        <s className="text-secondary ms-2">{money(product.old_price, currency)}</s>
      )}
    </p>
  )
}

const ProductCard = ({ product, onWishlist }) => {
  const to = `/detail/${product.slug}`
  const off = discount(product)
  // A size or colour has to be chosen on the product page
  const hasOptions = product.size.length > 0 || product.color.length > 0
  return (
    <article className="card h-100 product-card position-relative">
      {off > 0 && <span className="badge off-badge">-{off}%</span>}
      {product.sale_percent > 0 && <span className="badge text-bg-danger flash-badge"><i className="fa-solid fa-fire flame me-1" aria-hidden="true" />Hot</span>}
      <Link to={to} tabIndex={-1} aria-hidden="true">
        <img src={product.image} alt="" loading="lazy" />
      </Link>
      <div className="card-body p-2 d-flex flex-column">
        <h3 className="small mb-1"><Link to={to}>{product.title}</Link></h3>
        <Price product={product} />
        {product.in_stock && product.stock_qty <= 5 && <p className="small text-danger mb-0">Only {product.stock_qty} left</p>}
        {product.rating_count > 0 && (
          <p className="small mb-0"><Stars rating={product.product_rating} /> <span className="text-secondary">({product.rating_count})</span></p>
        )}
        {product.vendor && (
          <p className="small text-secondary mb-2">By <Link to={`/shop/${product.vendor.slug}`}>{product.vendor.name}</Link></p>
        )}
        <div className="mt-auto d-flex gap-1 align-items-start">
          <div className="flex-grow-1 d-grid">
            {hasOptions && product.in_stock
              ? <Link className="btn btn-primary btn-sm mb-3" to={to}>Choose options</Link>
              : <AddToCart product={product} choice={NO_CHOICE} small />}
          </div>
          <WishlistButton product={product} onChange={onWishlist} />
        </div>
      </div>
    </article>
  )
}

export default ProductCard
