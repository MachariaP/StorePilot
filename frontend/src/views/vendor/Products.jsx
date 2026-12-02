import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useCurrencyStore } from '../../store/currency'
import { money } from '../../utils/money'
import { send } from '../../utils/send'
import { notify } from '../../utils/toast'
import useGet from '../../utils/useGet'
import Loaded from '../Loaded'

const STATUSES = [['', 'All'], ['published', 'Published'], ['draft', 'Draft'], ['in_review', 'In review'], ['disabled', 'Disabled']]

const SORTS = {
  latest: ['Latest first', (a, b) => b.date.localeCompare(a.date)],
  oldest: ['Oldest first', (a, b) => a.date.localeCompare(b.date)],
  orders: ['Most ordered', (a, b) => b.orders - a.orders],
  price: ['Highest price', (a, b) => Number(b.price) - Number(a.price)],
}

export const ProductTable = ({ products, onDelete, compact = false }) => {
  const currency = useCurrencyStore((state) => state.currency)
  if (products.length === 0) return <p>No products here.</p>
  return (
    <div className="table-responsive">
      <table className="table align-middle">
        <thead><tr><th>Product</th><th className="text-end">Price</th><th className="text-end">Stock</th><th className="text-end">Orders</th><th>Status</th><th /></tr></thead>
        <tbody>
          {products.map((product) => (
            <tr key={product.id}>
              <th scope="row">
                {product.status === 'published' ? <Link to={`/detail/${product.slug}`}>{product.title}</Link> : product.title}
              </th>
              <td className="text-end">{money(product.price, currency)}</td>
              <td className="text-end">{product.stock_qty}</td>
              <td className="text-end">{product.orders ?? 0}</td>
              <td className="text-capitalize">{product.status.replace('_', ' ')}</td>
              <td className="text-end text-nowrap">
                {product.status === 'published' && (
                  <Link className="btn btn-sm btn-outline-secondary me-1" to={`/detail/${product.slug}`} aria-label={`View ${product.title}`}>
                    <i className="fa-solid fa-eye" aria-hidden="true" />
                  </Link>
                )}
                <Link className="btn btn-sm btn-outline-primary" to={`/vendor/products/${product.pid}/edit`}
                  aria-label={`Edit ${product.title}`}>
                  <i className="fa-solid fa-pen" aria-hidden="true" />
                </Link>
                {!compact && (
                  <button type="button" className="btn btn-sm btn-outline-danger ms-1" aria-label={`Delete ${product.title}`}
                    onClick={() => onDelete?.(product)}>
                    <i className="fa-solid fa-trash" aria-hidden="true" />
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

const Products = () => {
  const [status, setStatus] = useState('')
  const products = useGet(`vendor/products/?status=${status}`, { auth: true })
  const [error, setError] = useState(null)
  const [sort, setSort] = useState('latest')

  const remove = async (product) => {
    if (!window.confirm(`Delete ${product.title}? This cannot be undone.`)) return
    const result = await send('delete', `vendor/products/${product.pid}/`, undefined, 'Could not delete the product.')
    setError(result.error)
    if (!result.error) {
      notify('Product deleted')
      products.reload()
    }
  }

  return (
    <>
      <h1 className="h3 mb-3">Products</h1>
      <select className="form-select w-auto mb-3 d-inline-block me-2" aria-label="Sort products" value={sort}
        onChange={(event) => setSort(event.target.value)}>
        {Object.entries(SORTS).map(([value, [label]]) => <option key={value} value={value}>{label}</option>)}
      </select>
      <select className="form-select w-auto mb-3 d-inline-block" aria-label="Filter by status" value={status}
        onChange={(event) => setStatus(event.target.value)}>
        {STATUSES.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </select>
      {error && <p role="alert" className="alert alert-danger">{error}</p>}
      <Loaded result={products} what="your products">{(data) => <ProductTable products={data.toSorted(SORTS[sort][1])} onDelete={remove} />}</Loaded>
    </>
  )
}

export default Products
