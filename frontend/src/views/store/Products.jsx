import { Link } from 'react-router-dom'
import useGet from '../../utils/useGet'
import usePageMeta from '../../utils/usePageMeta'
import Loaded from '../Loaded'
import ProductGrid from './ProductGrid'

export const Categories = ({ categories }) => (
  <ul className="list-unstyled d-flex flex-wrap justify-content-center gap-4 mb-0">
    {categories.map((category) => (
      <li key={category.id}>
        <Link className="category-link d-block text-center" to={`/category/${encodeURIComponent(category.slug)}`}>
          <img src={category.image} alt="" width="88" height="88" className="rounded-circle d-block mx-auto mb-2" />
          <span className="fw-semibold">{category.title}</span>
        </Link>
      </li>
    ))}
  </ul>
)

const Products = () => {
  const products = useGet('products/?page=1&sort=featured')
  const categories = useGet('category/')
  usePageMeta('')

  return (
    <main className="flex-grow-1">
      <section className="hero py-5">
        <div className="container text-center">
          <h1 className="display-6 mb-2">Shop from independent sellers</h1>
          <p className="text-secondary mb-4">Pay by M-Pesa or card, and follow your order to the door.</p>
          {categories.data?.length > 0 && <Categories categories={categories.data} />}
        </div>
      </section>
      <section className="container py-5">
        <h2 className="h3 text-center mb-4">Featured products</h2>
        <Loaded result={products} what="products">
          {(data) => (data.results.length === 0
            ? <p className="text-center">No products here yet.</p>
            : <ProductGrid products={data.results} />)}
        </Loaded>
        <p className="text-center mt-4"><Link className="btn btn-outline-primary" to="/products">Browse all products</Link></p>
      </section>
    </main>
  )
}

export default Products
