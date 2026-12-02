import { Link, useParams } from 'react-router-dom'
import useGet from '../../utils/useGet'
import { Price } from './ProductCard'

export const ProductView = ({ product }) => (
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
      <Price product={product} />
      <p className={product.in_stock ? 'text-success' : 'text-danger'}>
        {product.in_stock ? 'In stock' : 'Out of stock'}
      </p>
      <p style={{ whiteSpace: 'pre-line' }}>{product.description}</p>
      {product.size.length > 0 && (
        <>
          <h2 className="h6">Sizes</h2>
          <ul className="list-inline">
            {product.size.map((size) => (
              <li key={size.id} className="list-inline-item badge text-bg-secondary p-2">{size.name}</li>
            ))}
          </ul>
        </>
      )}
      {product.color.length > 0 && (
        <>
          <h2 className="h6">Colours</h2>
          <ul className="list-inline">
            {product.color.map((color) => (
              <li key={color.id} className="list-inline-item">
                <span className="d-inline-block rounded-circle border align-middle me-1" aria-hidden="true"
                  style={{ width: 24, height: 24, backgroundColor: color.color_code }} />
                {color.name}
              </li>
            ))}
          </ul>
        </>
      )}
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
      {product.data && <ProductView product={product.data} />}
    </main>
  )
}

export default ProductDetail
