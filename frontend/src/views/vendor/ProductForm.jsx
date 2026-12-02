import { useState } from 'react'
import useGet from '../../utils/useGet'

const EMPTY = { title: '', description: '', category: '', price: '', old_price: '0', shipping_amount: '0', stock_qty: '1', status: 'draft' }
const NUMBERS = [['price', 'Price (KES)', '0.01'], ['old_price', 'Old price (KES)', '0.01'],
  ['shipping_amount', 'Shipping (KES)', '0.01'], ['stock_qty', 'In stock', '1']]
const STATUSES = [['draft', 'Draft'], ['in_review', 'In review'], ['published', 'Published'], ['disabled', 'Disabled']]

export const startingValues = (product) =>
  Object.fromEntries(Object.keys(EMPTY).map((name) =>
    [name, product ? (name === 'category' ? product.category?.id : product[name]) ?? '' : EMPTY[name]]))

const ProductForm = ({ product }) => {
  const [values, setValues] = useState(() => startingValues(product))
  const [image, setImage] = useState(null)
  const categories = useGet('category/')
  const change = ({ target }) => setValues((old) => ({ ...old, [target.name]: target.value }))

  return (
    <form>
      <label className="form-label w-100">Title
        <input className="form-control mt-1" name="title" maxLength="100" required value={values.title} onChange={change} />
      </label>
      <label className="form-label w-100">Description
        <textarea className="form-control mt-1" name="description" rows="4" value={values.description} onChange={change} />
      </label>
      <label className="form-label w-100">Category
        <select className="form-select mt-1" name="category" value={values.category} onChange={change}>
          <option value="">None</option>
          {categories.data?.map((item) => <option key={item.id} value={item.id}>{item.title}</option>)}
        </select>
      </label>
      <div className="row">
        {NUMBERS.map(([name, label, step]) => (
          <label className="form-label col-sm-6" key={name}>{label}
            <input className="form-control mt-1" name={name} type="number" min="0" step={step} required
              value={values[name]} onChange={change} />
          </label>
        ))}
      </div>
      <label className="form-label w-100">Status
        <select className="form-select mt-1" name="status" value={values.status} onChange={change}>
          {STATUSES.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select>
      </label>
      <label className="form-label w-100">Main picture
        <input className="form-control mt-1" type="file" accept="image/png,image/jpeg,image/gif,image/webp"
          onChange={(event) => setImage(event.target.files[0] ?? null)} />
      </label>
      {image && <p className="small text-secondary">Chosen: {image.name}</p>}
      <button type="submit" className="btn btn-primary" disabled>Saving is coming soon</button>
    </form>
  )
}

export default ProductForm
