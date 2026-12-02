import useGet from '../../utils/useGet'
import ProductGrid from '../store/ProductGrid'

const Wishlist = () => {
  const wishes = useGet('customer/wishlist/', { auth: true })

  return (
    <>
      <h1 className="h3 mb-3">Wishlist</h1>
      {wishes.loading && <p role="status">Loading your wishlist…</p>}
      {wishes.error && <p role="alert" className="alert alert-danger">Could not load your wishlist.</p>}
      {wishes.data?.length === 0 && <p>Nothing in your wishlist yet.</p>}
      {wishes.data && <ProductGrid products={wishes.data.map((wish) => wish.product)} onWishlist={wishes.reload} />}
    </>
  )
}

export default Wishlist
