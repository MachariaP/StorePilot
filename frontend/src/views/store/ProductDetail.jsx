import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { discount } from '../../utils/discount'
import useGet from '../../utils/useGet'
import usePageMeta from '../../utils/usePageMeta'
import Stars from '../Stars'
import AddToCart from './AddToCart'
import DeliveryCountry from './DeliveryCountry'
import { Price } from './ProductCard'
import ProductOptions from './ProductOptions'
import ProductReviews from './ProductReviews'
import WishlistButton from './WishlistButton'

export const ProductView = ({ product }) => {
  const [choice, setChoice] = useState({ size: '', color: '', qty: 1 })
  const pictures = [product.image, ...product.gallery.map((item) => item.image)]
  const [picture, setPicture] = useState(0)
  // A size with its own price replaces the product price, as the cart does on the server
  const size = product.size.find((item) => item.name === choice.size)
  const shown = size && Number(size.price) > 0 ? { ...product, price: size.price } : product
  const off = discount(shown)
  const facts = [
    ...product.specification.map((item) => [item.title, item.content]),
    ...(product.category ? [['Category', product.category.title]] : []),
    ['Availability', product.in_stock ? `${product.stock_qty} in stock` : 'Out of stock'],
  ]

  return (
    <div className="row g-4 g-lg-5">
      <div className="col-md-6">
        <img src={pictures[picture]} alt={product.title} className="gallery-main rounded mb-3" />
        {pictures.length > 1 && (
          <div className="d-flex gap-2 overflow-auto pb-1">
            {pictures.map((source, index) => (
              <button type="button" className="thumb flex-shrink-0" key={source} aria-pressed={picture === index}
                aria-label={`Show picture ${index + 1}`} onClick={() => setPicture(index)}>
                <img src={source} alt="" width="80" height="80" style={{ objectFit: 'cover' }} />
              </button>
            ))}
          </div>
        )}
      </div>
      <div className="col-md-6">
        {product.category && <p className="text-secondary mb-1">{product.category.title}</p>}
        <h1 className="h2">{product.title}</h1>
        {product.vendor && <p className="mb-1">Sold by <Link to={`/shop/${product.vendor.slug}`}>{product.vendor.name}</Link></p>}
        <p className="mb-2">
          <Stars rating={product.product_rating} />{' '}
          <a className="small" href="#reviews">
            {product.rating_count > 0 ? `${product.rating_count} review${product.rating_count > 1 ? 's' : ''}` : 'No reviews yet'}
          </a>
        </p>
        <div className="d-flex align-items-center gap-3 mb-1">
          <Price product={shown} />
          {off > 0 && <span className="badge text-bg-danger">{off}% off</span>}
        </div>
        <p className={product.in_stock ? 'text-success' : 'text-danger'}>{product.in_stock ? 'In stock' : 'Out of stock'}</p>
        <ProductOptions product={product} choice={choice} onChange={setChoice} />
        <DeliveryCountry />
        <div className="d-flex gap-2 align-items-start">
          <AddToCart product={product} choice={choice} />
          <WishlistButton product={product} />
        </div>
      </div>
      <section className="col-lg-7" aria-labelledby="specs">
        <h2 className="h4" id="specs">Specifications</h2>
        <table className="table table-striped mb-4">
          <tbody>
            {facts.map(([title, content]) => <tr key={title}><th scope="row" className="w-50">{title}</th><td>{content}</td></tr>)}
          </tbody>
        </table>
        <h2 className="h4">About this product</h2>
        <p style={{ whiteSpace: 'pre-line' }}>{product.description || 'The shop has not described this product yet.'}</p>
      </section>
      {product.vendor && (
        <section className="col-lg-5" aria-labelledby="seller">
          <div className="border rounded p-3">
            <h2 className="h5" id="seller">Sold by {product.vendor.name}</h2>
            {product.vendor.code && <p className="small text-secondary mb-2">Shop ID {product.vendor.code}</p>}
            <p style={{ whiteSpace: 'pre-line' }}>{product.vendor.description}</p>
            <Link className="btn btn-outline-primary" to={`/shop/${product.vendor.slug}`}>Visit the shop</Link>
          </div>
        </section>
      )}
      <section className="col-12" aria-labelledby="reviews">
        <h2 className="h4" id="reviews">Reviews</h2>
        <ProductReviews productId={product.id} />
      </section>
      <div className="action-bar lowest d-md-none">
        <Price product={shown} />
        <div><AddToCart product={product} choice={choice} /></div>
      </div>
    </div>
  )
}

const ProductDetail = () => {
  const { slug } = useParams()
  const product = useGet(`products/${encodeURIComponent(slug)}/`)
  usePageMeta(product.data?.title ?? 'Product', product.data?.description || undefined)

  return (
    <main className="container py-3 flex-grow-1">
      <div className="panel">
      <p><Link to="/">← All products</Link></p>
      {product.loading && <p role="status">Loading…</p>}
      {product.error && (
        <p role="alert" className="alert alert-danger">
          {product.error.response?.status === 404 ? 'This product is not available.' : 'Could not load the product.'}
        </p>
      )}
      {product.data && (
        <ProductView key={product.data.id} product={product.data} />
      )}
      </div>
    </main>
  )
}

export default ProductDetail
