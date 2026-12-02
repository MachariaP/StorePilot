import { Link, useSearchParams } from 'react-router-dom'
import useGet from '../../utils/useGet'
import Loaded from '../Loaded'
import ProductGrid from './ProductGrid'

export const Categories = ({ categories, selected }) => (
  <ul className="list-unstyled d-flex flex-wrap justify-content-center gap-4 mb-0">
    {categories.map((category) => (
      <li key={category.id}>
        <Link className="category-link d-block text-center" aria-current={selected === category.slug ? 'true' : undefined}
          to={selected === category.slug ? '/' : `/?category=${encodeURIComponent(category.slug)}`}>
          <img src={category.image} alt="" width="88" height="88" className="rounded-circle d-block mx-auto mb-2" />
          <span className="fw-semibold">{category.title}</span>
        </Link>
      </li>
    ))}
  </ul>
)

// Featured products lead; with a category chosen, only its products show
export const shelf = (products, category) =>
  products
    .filter((product) => !category || product.category?.slug === category)
    .toSorted((a, b) => Boolean(b.featured) - Boolean(a.featured))

const Products = () => {
  const products = useGet('products/')
  const categories = useGet('category/')
  const [params] = useSearchParams()
  const selected = params.get('category')
  const title = categories.data?.find((item) => item.slug === selected)?.title

  return (
    <main className="flex-grow-1">
      <section className="hero py-5">
        <div className="container text-center">
          <h1 className="display-6 mb-2">Shop from independent sellers</h1>
          <p className="text-secondary mb-4">Pay by M-Pesa or card, and follow your order to the door.</p>
          {categories.data?.length > 0 && <Categories categories={categories.data} selected={selected} />}
        </div>
      </section>
      <section className="container py-5">
        <h2 className="h3 text-center mb-4">{title ?? 'Featured products'}</h2>
        <Loaded result={products} what="products">
          {(data) => {
            const shown = shelf(data, selected)
            return shown.length === 0 ? <p className="text-center">No products here yet.</p> : <ProductGrid products={shown} />
          }}
        </Loaded>
      </section>
    </main>
  )
}

export default Products
