import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useCurrencyStore } from '../../store/currency'
import { discount } from '../../utils/discount'
import { money } from '../../utils/money'
import Stars from '../Stars'
import AddToCart from './AddToCart'
import ProductOptions from './ProductOptions'
import WishlistButton from './WishlistButton'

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
  const [choice, setChoice] = useState({ size: '', color: '', qty: 1 })
  const size = product.size.find((item) => item.name === choice.size)
  const shown = size && Number(size.price) > 0 ? { ...product, price: size.price } : product
  const off = discount(shown)
  return (
    <article className="card h-100 product-card text-center position-relative">
      {off > 0 && <span className="badge text-bg-danger off-badge">{off}% off</span>}
      <Link to={to} tabIndex={-1} aria-hidden="true">
        <img src={product.image} alt="" loading="lazy" />
      </Link>
      <div className="card-body d-flex flex-column">
        {product.vendor && (
          <p className="small text-secondary mb-1">By <Link to={`/shop/${product.vendor.slug}`}>{product.vendor.name}</Link></p>
        )}
        <h3 className="h6 mb-1"><Link to={to}>{product.title}</Link></h3>
        {product.rating_count > 0 && (
          <p className="small mb-1"><Stars rating={product.product_rating} /> <span className="text-secondary">({product.rating_count})</span></p>
        )}
        <Price product={shown} />
        <details className="text-start mt-2 small">
          <summary>Choose options</summary>
          <div className="pt-2">
            <ProductOptions product={product} choice={choice} onChange={setChoice} />
          </div>
        </details>
        <div className="mt-auto pt-3 d-flex gap-2 align-items-start justify-content-center">
          <AddToCart product={product} choice={choice} />
          <WishlistButton product={product} onChange={onWishlist} />
        </div>
      </div>
    </article>
  )
}

export default ProductCard
