import ProductCard from './ProductCard'

const ProductGrid = ({ products, onWishlist }) => (
  <div className="row row-cols-1 row-cols-sm-2 row-cols-lg-3 row-cols-xl-4 g-4">
    {products.map((product) => (
      <div className="col" key={product.id}><ProductCard product={product} onWishlist={onWishlist} /></div>
    ))}
  </div>
)

export default ProductGrid
