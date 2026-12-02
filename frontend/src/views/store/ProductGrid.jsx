import ProductCard from './ProductCard'

const ProductGrid = ({ products }) => (
  <div className="row row-cols-1 row-cols-sm-2 row-cols-lg-3 g-4">
    {products.map((product) => (
      <div className="col" key={product.id}><ProductCard product={product} /></div>
    ))}
  </div>
)

export default ProductGrid
