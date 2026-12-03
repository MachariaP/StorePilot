import { useSearchParams } from 'react-router-dom'
import ProductGrid from './ProductGrid'

const SIZE = 12 // the server's page size

export const usePage = () => {
  const [params, setParams] = useSearchParams()
  const page = Number(params.get('page') ?? 1)
  const turn = (to) => setParams((old) => {
    const next = new URLSearchParams(old)
    next.set('page', String(to))
    return next
  })
  return [page, turn]
}

// One page of products, as the API sends it, with buttons for the others
const PagedProducts = ({ data, page, onTurn, empty, count }) => (
  <>
    {count && <p className="text-secondary">{data.count} product{data.count === 1 ? '' : 's'}</p>}
    {data.results.length === 0 ? <p>{empty}</p> : <ProductGrid products={data.results} />}
    {(data.previous || data.next) && (
      <nav className="d-flex justify-content-center align-items-center gap-3 mt-4" aria-label="Pages">
        <button type="button" className="btn btn-outline-primary" disabled={!data.previous} onClick={() => onTurn(page - 1)}>Previous</button>
        <span>Page {page} of {Math.ceil(data.count / SIZE)}</span>
        <button type="button" className="btn btn-outline-primary" disabled={!data.next} onClick={() => onTurn(page + 1)}>Next</button>
      </nav>
    )}
  </>
)

export default PagedProducts
