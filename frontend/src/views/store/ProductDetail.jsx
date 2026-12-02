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

const TABS = [['details', 'Details'], ['seller', 'Seller'], ['reviews', 'Reviews']]

export const ProductView = ({ product }) => {
  const [choice, setChoice] = useState({ size: '', color: '', qty: 1 })
  const pictures = [product.image, ...product.gallery.map((item) => item.image)]
  const [picture, setPicture] = useState(0)
  const [tab, setTab] = useState('details')
  // A size with its own price replaces the product price, as the cart does on the server
  const size = product.size.find((item) => item.name === choice.size)
  const shown = size && Number(size.price) > 0 ? { ...product, price: size.price } : product
  const off = discount(shown)

  return (
    <div className="row g-5">
      <div className="col-md-6">
        <img src={pictures[picture]} alt={product.title} className="gallery-main rounded mb-3" />
        {pictures.length > 1 && (
          <div className="d-flex flex-wrap gap-2">
            {pictures.map((source, index) => (
              <button type="button" className="thumb" key={source} aria-pressed={picture === index}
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
          <button type="button" className="btn btn-link btn-sm p-0 align-baseline" onClick={() => setTab('reviews')}>
            {product.rating_count > 0 ? `${product.rating_count} review${product.rating_count > 1 ? 's' : ''}` : 'No reviews yet'}
          </button>
        </p>
        <div className="d-flex align-items-center gap-3 mb-1">
          <Price product={shown} />
          {off > 0 && <span className="badge text-bg-danger">{off}% off</span>}
        </div>
        <p className={product.in_stock ? 'text-success' : 'text-danger'}>{product.in_stock ? 'In stock' : 'Out of stock'}</p>
        <p style={{ whiteSpace: 'pre-line', maxWidth: '36rem' }}>{product.description}</p>
        <ProductOptions product={product} choice={choice} onChange={setChoice} />
        <DeliveryCountry />
        <div className="d-flex gap-2 align-items-start">
          <AddToCart product={product} choice={choice} />
          <WishlistButton product={product} />
        </div>
      </div>
      <div className="col-12">
        <div className="nav nav-tabs mb-3" role="tablist">
          {TABS.map(([key, label]) => (
            <button type="button" role="tab" id={`tab-${key}`} aria-selected={tab === key} key={key}
              className={`nav-link${tab === key ? ' active' : ''}`} onClick={() => setTab(key)}>{label}</button>
          ))}
        </div>
        <div role="tabpanel" aria-labelledby={`tab-${tab}`}>
          {tab === 'details' && (product.specification.length === 0 ? <p>No further details.</p> : (
            <table className="table table-striped">
              <tbody>
                {product.specification.map((item) => (
                  <tr key={item.id}><th scope="row">{item.title}</th><td>{item.content}</td></tr>
                ))}
              </tbody>
            </table>
          ))}
          {tab === 'seller' && product.vendor && (
            <>
              <h2 className="h5">{product.vendor.name}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{product.vendor.description}</p>
              <Link className="btn btn-outline-primary" to={`/shop/${product.vendor.slug}`}>Visit the shop</Link>
            </>
          )}
          {tab === 'reviews' && <ProductReviews productId={product.id} />}
        </div>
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
