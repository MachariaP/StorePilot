import { Link } from 'react-router-dom'
import { discount } from '../../utils/discount'
import useGet from '../../utils/useGet'
import usePageMeta from '../../utils/usePageMeta'
import Loaded from '../Loaded'
import ProductCard from './ProductCard'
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

export const Deals = ({ products }) => {
  const deals = products.filter((product) => discount(product) > 0).toSorted((a, b) => discount(b) - discount(a))
  if (deals.length === 0) return null
  return (
    <section className="mb-3" aria-labelledby="deals">
      <div className="panel-head d-flex justify-content-between align-items-center">
        <h2 id="deals"><i className="fa-solid fa-tags me-2" aria-hidden="true" />Today’s deals</h2>
        <Link to="/products?sort=price">See all</Link>
      </div>
      <div className="panel rounded-top-0">
        <div className="deal-row">{deals.map((product) => <ProductCard key={product.id} product={product} />)}</div>
      </div>
    </section>
  )
}

const Products = () => {
  const products = useGet('products/?page=1&sort=featured')
  const categories = useGet('category/')
  usePageMeta('')

  return (
    <main className="flex-grow-1 container py-3">
      <div className="row g-3 mb-3">
        {categories.data?.length > 0 && (
          <nav className="col-lg-2 d-none d-lg-block" aria-label="Shop by category">
            <ul className="panel list-unstyled side-categories h-100 mb-0">
              {categories.data.map((category) => (
                <li key={category.id}>
                  <Link to={`/category/${encodeURIComponent(category.slug)}`}>
                    <img src={category.image} alt="" width="28" height="28" className="rounded" />{category.title}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        )}
        <div className="col">
          <section className="banner h-100 d-flex flex-column justify-content-center p-4 p-lg-5">
            <p className="text-uppercase fw-semibold mb-2">Independent shops, one cart</p>
            <h1 className="display-5 fw-bold">Shop from independent sellers</h1>
            <p className="mb-4" style={{ maxWidth: '28rem' }}>Pay by M-Pesa or card, and follow your order to the door.</p>
            <div><Link className="btn btn-light fw-bold px-4" to="/products">Shop now</Link></div>
          </section>
        </div>
        <div className="col-lg-2 d-none d-lg-flex flex-column gap-3">
          <Link className="panel promo flex-fill" to="/sell">
            <i className="fa-solid fa-store fa-lg text-primary mb-2" aria-hidden="true" />
            <strong className="d-block">Sell with us</strong><span className="small">Open your shop</span>
          </Link>
          <Link className="panel promo flex-fill" to="/help">
            <i className="fa-solid fa-circle-question fa-lg text-primary mb-2" aria-hidden="true" />
            <strong className="d-block">Need help?</strong><span className="small">Paying and delivery</span>
          </Link>
        </div>
      </div>
      <Loaded result={products} what="products">
        {(data) => (data.results.length === 0 ? <p className="panel text-center">No products here yet.</p> : (
          <>
            <Deals products={data.results} />
            {categories.data?.length > 0 && (
              <section className="panel mb-3" aria-labelledby="by-category">
                <h2 className="h5 mb-3" id="by-category">Shop by category</h2>
                <Categories categories={categories.data} />
              </section>
            )}
            <section className="panel" aria-labelledby="featured">
              <h2 className="h5 mb-3" id="featured">Featured products</h2>
              <ProductGrid products={data.results} />
              <p className="text-center mt-3 mb-0"><Link className="btn btn-outline-primary" to="/products">Browse all products</Link></p>
            </section>
          </>
        ))}
      </Loaded>
    </main>
  )
}

export default Products
