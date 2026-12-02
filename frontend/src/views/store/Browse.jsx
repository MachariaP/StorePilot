import { useParams, useSearchParams } from 'react-router-dom'
import useGet from '../../utils/useGet'
import usePageMeta from '../../utils/usePageMeta'
import Loaded from '../Loaded'
import ProductGrid from './ProductGrid'

const SORTS = [['newest', 'Newest'], ['featured', 'Featured'], ['price', 'Price: low to high'],
  ['-price', 'Price: high to low'], ['rating', 'Best rated']]
const KEYS = ['sort', 'min_price', 'max_price', 'in_stock']

export const browsePath = (slug, params) => {
  const query = new URLSearchParams({ page: params.get('page') ?? '1', sort: 'newest' })
  if (slug) query.set('category', slug)
  for (const key of KEYS) if (params.get(key)) query.set(key, params.get(key))
  return `products/?${query}`
}

export const Filters = ({ params, onApply }) => {
  const submit = (event) => {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    onApply(Object.fromEntries([...form].filter(([, value]) => value !== '')))
  }

  return (
    <form className="row g-2 align-items-end mb-4" onSubmit={submit} key={params.toString()}>
      <label className="col-sm-3">Sort by
        <select className="form-select mt-1" name="sort" defaultValue={params.get('sort') ?? 'newest'}>
          {SORTS.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select>
      </label>
      <label className="col-6 col-sm-2">Lowest price
        <input className="form-control mt-1" name="min_price" type="number" min="0" defaultValue={params.get('min_price') ?? ''} />
      </label>
      <label className="col-6 col-sm-2">Highest price
        <input className="form-control mt-1" name="max_price" type="number" min="0" defaultValue={params.get('max_price') ?? ''} />
      </label>
      <label className="col-sm-2 form-check ms-2 mb-2">
        <input className="form-check-input" type="checkbox" name="in_stock" value="true" defaultChecked={params.get('in_stock') === 'true'} />
        <span className="form-check-label">In stock only</span>
      </label>
      <div className="col-sm-2"><button type="submit" className="btn btn-primary w-100">Apply</button></div>
    </form>
  )
}

const Browse = () => {
  const { slug } = useParams()
  const [params, setParams] = useSearchParams()
  const categories = useGet('category/')
  const products = useGet(browsePath(slug, params))
  const title = categories.data?.find((item) => item.slug === slug)?.title ?? (slug ? 'Category' : 'All products')
  usePageMeta(title, `${title} from independent shops on StorePilot.`)
  const page = Number(params.get('page') ?? 1)
  const turn = (to) => setParams((old) => {
    const next = new URLSearchParams(old)
    next.set('page', String(to))
    return next
  })

  return (
    <main className="container py-3 flex-grow-1">
      <div className="panel">
      <h1 className="h2 mb-3">{title}</h1>
      <Filters params={params} onApply={(values) => setParams(values)} />
      <Loaded result={products} what="products">
        {(data) => (
          <>
            <p className="text-secondary">{data.count} product{data.count === 1 ? '' : 's'}</p>
            {data.results.length === 0 ? <p>Nothing matches these filters.</p> : <ProductGrid products={data.results} />}
            {(data.previous || data.next) && (
              <nav className="d-flex justify-content-center align-items-center gap-3 mt-4" aria-label="Pages">
                <button type="button" className="btn btn-outline-primary" disabled={!data.previous} onClick={() => turn(page - 1)}>Previous</button>
                <span>Page {page} of {Math.ceil(data.count / 12)}</span>
                <button type="button" className="btn btn-outline-primary" disabled={!data.next} onClick={() => turn(page + 1)}>Next</button>
              </nav>
            )}
          </>
        )}
      </Loaded>
      </div>
    </main>
  )
}

export default Browse
