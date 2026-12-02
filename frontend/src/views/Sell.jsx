import { Link } from 'react-router-dom'
import { useAuthStore } from '../store/auth'
import usePageMeta from '../utils/usePageMeta'
import SellerSignup from './SellerSignup'

const Sell = () => {
  const loggedIn = useAuthStore((state) => state.isLoggedIn())
  const hasShop = useAuthStore((state) => state.allUserData?.vendor_id > 0)
  usePageMeta('Seller registration', 'Open a shop on StorePilot and sell to buyers across Kenya.')

  return (
    <main className="container py-5 flex-grow-1" style={{ maxWidth: '40rem' }}>
      <h1 className="h2">Sell on StorePilot</h1>
      <p>Register as a seller and set up your shop. Your products go on sale once we approve the shop.</p>
      {!loggedIn && <p>Only want to buy? <Link to="/register">Create a buyer account</Link> instead.</p>}
      {hasShop
        ? <p><Link className="btn btn-primary" to="/vendor/dashboard">Go to your shop</Link></p>
        : <SellerSignup loggedIn={loggedIn} />}
    </main>
  )
}

export default Sell
