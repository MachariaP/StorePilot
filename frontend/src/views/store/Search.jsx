import { useSearchParams } from 'react-router-dom'
import useGet from '../../utils/useGet'
import PagedProducts, { usePage } from './PagedProducts'
import usePageMeta from '../../utils/usePageMeta'

const Results = ({ query }) => {
  const [page, turn] = usePage()
  const products = useGet(`search/?query=${encodeURIComponent(query)}&page=${page}`)

  return (
    <>
      {products.loading && <p role="status">Searching…</p>}
      {products.error && <p role="alert" className="alert alert-danger">Could not search the products.</p>}
      {products.data && <PagedProducts data={products.data} page={page} onTurn={turn} count empty="No products match your search." />}
    </>
  )
}

const Search = () => {
  const [params] = useSearchParams()
  const query = (params.get('query') ?? '').trim()
  usePageMeta('Search')

  return (
    <main className="container py-4 flex-grow-1">
      <h1 className="h3 mb-4">{query ? `Results for “${query}”` : 'Search'}</h1>
      {query ? <Results query={query} /> : <p>Type a product name in the search box.</p>}
    </main>
  )
}

export default Search
