import { useState } from 'react'
import { productForm } from '../../utils/productForm'
import { send } from '../../utils/send'
import { notify } from '../../utils/toast'
import { flatCategories } from '../../utils/categories'
import useGet from '../../utils/useGet'
import Preview from '../Preview'
import Rows from './Rows'

const EMPTY = { title: '', description: '', category: '', price: '', old_price: '0', shipping_amount: '0', stock_qty: '1', status: 'draft' }
const NUMBERS = [['price', 'Price (KES)', '0.01'], ['old_price', 'Old price (KES)', '0.01'],
  ['shipping_amount', 'Shipping (KES)', '0.01'], ['stock_qty', 'In stock', '1']]
const STATUSES = [['draft', 'Draft'], ['in_review', 'In review'], ['published', 'Published'], ['disabled', 'Disabled']]

const LISTS = [
  ['specifications', 'Specifications', [['title', 'Title', 'text'], ['content', 'Content', 'text']]],
  ['colors', 'Colours', [['name', 'Name', 'text'], ['color_code', 'Colour', 'color', '#000000']]],
  ['sizes', 'Sizes', [['name', 'Name', 'text'], ['price', 'Price (KES, 0 keeps the product price)', 'number', '0']]],
]

// The API calls them specification, color and size when reading
export const startingDetails = (product) => ({
  specifications: (product?.specification ?? []).map(({ title, content }) => ({ title, content })),
  colors: (product?.color ?? []).map(({ name, color_code }) => ({ name, color_code })),
  sizes: (product?.size ?? []).map(({ name, price }) => ({ name, price })),
})

export const startingValues = (product) =>
  Object.fromEntries(Object.keys(EMPTY).map((name) =>
    [name, product ? (name === 'category' ? product.category?.id : product[name]) ?? '' : EMPTY[name]]))

const ProductForm = ({ product, onSaved }) => {
  const [values, setValues] = useState(() => startingValues(product))
  const [image, setImage] = useState(null)
  const [gallery, setGallery] = useState([])
  const [details, setDetails] = useState(() => startingDetails(product))
  const [remove, setRemove] = useState([])
  const categories = useGet('category/')
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)
  const change = ({ target }) => setValues((old) => ({ ...old, [target.name]: target.value }))

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError(null)
    const form = productForm(values, { ...details, remove_images: remove }, image, gallery)
    const path = product ? `vendor/products/${product.pid}/` : 'vendor/products/'
    const result = await send(product ? 'patch' : 'post', path, form, 'Could not save the product.')
    setBusy(false)
    if (result.error) return setError(result.error)
    notify('Product saved')
    onSaved?.()
  }

  return (
    <form onSubmit={submit}>
      <label className="form-label w-100">Title
        <input className="form-control mt-1" name="title" maxLength="100" required value={values.title} onChange={change} />
      </label>
      <label className="form-label w-100">Description
        <textarea className="form-control mt-1" name="description" rows="4" value={values.description} onChange={change} />
      </label>
      <label className="form-label w-100">Category
        <select className="form-select mt-1" name="category" value={values.category} onChange={change}>
          <option value="">None</option>
          {flatCategories(categories.data).map((item) => <option key={item.id} value={item.id}>{'— '.repeat(item.depth)}{item.title}</option>)}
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
      <Preview file={image} />
      {LISTS.map(([key, legend, fields]) => (
        <Rows key={key} legend={legend} fields={fields} rows={details[key]}
          onChange={(rows) => setDetails((old) => ({ ...old, [key]: rows }))} />
      ))}
      {product?.gallery.length > 0 && (
        <fieldset className="mb-3">
          <legend className="h6">Tick the pictures to remove</legend>
          <div className="d-flex flex-wrap gap-3">
            {product.gallery.map((item, index) => (
              <label className="text-center" key={item.id}>
                <img src={item.image} alt={`Picture ${index + 1}`} width="80" height="80" className="rounded d-block mb-1"
                  style={{ objectFit: 'cover' }} />
                <input type="checkbox" checked={remove.includes(item.id)}
                  onChange={() => setRemove((old) => (old.includes(item.id) ? old.filter((id) => id !== item.id) : [...old, item.id]))} />
              </label>
            ))}
          </div>
        </fieldset>
      )}
      <label className="form-label w-100">More pictures (up to 8)
        <input className="form-control mt-1" type="file" multiple accept="image/png,image/jpeg,image/gif,image/webp"
          onChange={(event) => setGallery([...event.target.files])} />
      </label>
      {gallery.length > 0 && <p className="small text-secondary">Chosen: {gallery.map((file) => file.name).join(', ')}</p>}
      {error && <p role="alert" className="alert alert-danger">{error}</p>}
      <button type="submit" className="btn btn-primary" disabled={busy}>{busy ? 'Saving…' : 'Save product'}</button>
    </form>
  )
}

export default ProductForm
