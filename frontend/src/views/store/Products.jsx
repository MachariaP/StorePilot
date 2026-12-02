import useGet from '../../utils/useGet'
import ProductCard from './ProductCard'

export const Categories = ({ categories }) => (
  <ul className="list-unstyled d-flex flex-wrap justify-content-center gap-4">
    {categories.map((category) => (
      <li key={category.id} className="text-center">
        <img src={category.image} alt="" width="100" height="100" className="rounded-circle d-block mx-auto"
          style={{ objectFit: 'cover' }} />
        <span className="fw-semibold">{category.title}</span>
      </li>
    ))}
  </ul>
)

const Products = () => {
  const products = useGet('products/')
  const categories = useGet('category/')

  return (
    <main className="container py-4 flex-grow-1">
      <h1 className="h3 mb-4">Products</h1>
      {products.loading && <p role="status">Loading products…</p>}
      {products.error && <p role="alert" className="alert alert-danger">Could not load the products.</p>}
      {products.data?.length === 0 && <p>No products yet.</p>}
      <div className="row row-cols-1 row-cols-sm-2 row-cols-lg-3 g-4">
        {products.data?.map((product) => (
          <div className="col" key={product.id}><ProductCard product={product} /></div>
        ))}
      </div>
      {categories.data?.length > 0 && (
        <section className="mt-5">
          <h2 className="h4 text-center mb-3">Categories</h2>
          <Categories categories={categories.data} />
        </section>
      )}
    </main>
  )
}

export default Products
