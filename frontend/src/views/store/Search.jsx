import { useSearchParams } from 'react-router-dom'
import useGet from '../../utils/useGet'
import ProductGrid from './ProductGrid'
import usePageMeta from '../../utils/usePageMeta'

const Results = ({ query }) => {
  const products = useGet(`search/?query=${encodeURIComponent(query)}`)

  return (
    <>
      {products.loading && <p role="status">Searching…</p>}
      {products.error && <p role="alert" className="alert alert-danger">Could not search the products.</p>}
      {products.data?.length === 0 && <p>No products match your search.</p>}
      {products.data && <ProductGrid products={products.data} />}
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
