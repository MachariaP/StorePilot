import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import useGet from '../../utils/useGet'
import AddToCart from './AddToCart'
import DeliveryCountry from './DeliveryCountry'
import { Price } from './ProductCard'
import ProductOptions from './ProductOptions'
import ProductReviews from './ProductReviews'
import WishlistButton from './WishlistButton'

export const ProductView = ({ product }) => {
  const [choice, setChoice] = useState({ size: '', color: '', qty: 1 })
  // A size with its own price replaces the product price, as the cart does on the server
  const size = product.size.find((item) => item.name === choice.size)
  const shown = size && Number(size.price) > 0 ? { ...product, price: size.price } : product

  return (
  <div className="row g-4">
    <div className="col-md-6">
      <img src={product.image} alt={product.title} className="img-fluid rounded mb-3" />
      {product.gallery.length > 0 && (
        <div className="d-flex flex-wrap gap-2">
          {product.gallery.map((picture, index) => (
            <a key={picture.id} href={picture.image} target="_blank" rel="noreferrer">
              <img src={picture.image} alt={`${product.title}, picture ${index + 1}`} width="90" height="90"
                className="rounded" style={{ objectFit: 'cover' }} />
            </a>
          ))}
        </div>
      )}
    </div>
    <div className="col-md-6">
      <h1 className="h3">{product.title}</h1>
      {product.category && <p className="text-secondary">{product.category.title}</p>}
      {product.vendor && <p>Sold by <Link to={`/shop/${product.vendor.slug}`}>{product.vendor.name}</Link></p>}
      <Price product={shown} />
      <p className={product.in_stock ? 'text-success' : 'text-danger'}>
        {product.in_stock ? 'In stock' : 'Out of stock'}
      </p>
      <p style={{ whiteSpace: 'pre-line' }}>{product.description}</p>
      <ProductOptions product={product} choice={choice} onChange={setChoice} />
      <DeliveryCountry />
      <AddToCart product={product} choice={choice} />
      <WishlistButton product={product} />
    </div>
    {product.specification.length > 0 && (
      <div className="col-12">
        <h2 className="h5">Specifications</h2>
        <table className="table table-striped">
          <tbody>
            {product.specification.map((item) => (
              <tr key={item.id}><th scope="row">{item.title}</th><td>{item.content}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
    )}
  </div>
  )
}

const ProductDetail = () => {
  const { slug } = useParams()
  const product = useGet(`products/${encodeURIComponent(slug)}/`)

  return (
    <main className="container py-4 flex-grow-1">
      <p><Link to="/">← All products</Link></p>
      {product.loading && <p role="status">Loading…</p>}
      {product.error && (
        <p role="alert" className="alert alert-danger">
          {product.error.response?.status === 404 ? 'This product is not available.' : 'Could not load the product.'}
        </p>
      )}
      {product.data && (
        <>
          <ProductView key={product.data.id} product={product.data} />
          <ProductReviews key={`reviews-${product.data.id}`} productId={product.data.id} />
        </>
      )}
    </main>
  )
}

export default ProductDetail
