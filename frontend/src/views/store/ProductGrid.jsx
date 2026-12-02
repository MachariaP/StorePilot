import ProductCard from './ProductCard'

const ProductGrid = ({ products, onWishlist }) => (
  <div className="row rise row-cols-2 row-cols-md-3 row-cols-lg-4 row-cols-xl-6 g-2">
    {products.map((product) => (
      <div className="col" key={product.id}><ProductCard product={product} onWishlist={onWishlist} /></div>
    ))}
  </div>
)

export default ProductGrid
