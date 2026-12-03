import { useEffect } from 'react'
import { Link } from 'react-router-dom'
import { useAuthStore } from '../../store/auth'
import { useCartStore } from '../../store/cart'
import { useCurrencyStore } from '../../store/currency'
import CategoryBar from './CategoryBar'
import Menu from './Menu'
import SearchBox from './SearchBox'

const MINE = [
  ['/customer/account', 'My account', 'fa-user'], ['/customer/orders', 'Orders', 'fa-box'],
  ['/customer/wishlist', 'Wishlist', 'fa-heart'],
]
const SIGNED_IN = [
  ...MINE, ['/customer/notifications', 'Notifications', 'fa-bell'], ['/customer/settings', 'Settings', 'fa-gear'],
  ['/logout', 'Log out', 'fa-right-from-bracket'],
]
const VISITOR = [...MINE, ['/register', 'Register', 'fa-user-plus']]
const VENDOR = [
  ['/vendor/dashboard', 'Dashboard', 'fa-gauge'], ['/vendor/products', 'Products', 'fa-boxes-stacked'],
  ['/vendor/products/new', 'Add product', 'fa-plus'], ['/vendor/orders', 'Orders', 'fa-receipt'],
  ['/vendor/earnings', 'Earnings', 'fa-sack-dollar'], ['/vendor/shop', 'Shop settings', 'fa-store'],
]
const HELP = [
  ['/help', 'Help centre', 'fa-circle-question'], ['/customer/orders', 'Track your order', 'fa-truck'],
  ['/returns', 'Returns and refunds', 'fa-rotate-left'], ['/terms', 'Terms', 'fa-file-lines'],
]

const StoreHeader = () => {
  const loggedIn = useAuthStore((state) => state.isLoggedIn())
  const userId = useAuthStore((state) => state.allUserData?.user_id)
  const hasShop = useAuthStore((state) => state.allUserData?.vendor_id > 0)
  const count = useCartStore((state) => state.count)
  const refresh = useCartStore((state) => state.refresh)
  const { currency, setCurrency } = useCurrencyStore()
  // Counted on load, and again on log in or out because members also see their own lines
  useEffect(() => {
    refresh()
  }, [refresh, userId])
  return (
    <header className="d-print-none">
      <a className="skip-link" href="#content">Skip to content</a>
      <div className="promo-bar py-1">
        <div className="container d-flex justify-content-between align-items-center gap-3">
          <Link to="/sell"><i className="fa-solid fa-star me-1" aria-hidden="true" />Sell on StorePilot</Link>
          <span className="d-none d-md-inline">Pay by M-Pesa or card</span>
          <select className="form-select form-select-sm" aria-label="Currency"
            value={currency} onChange={(e) => setCurrency(e.target.value)}>
            <option value="KES">KES (KSh)</option>
            <option value="USD">USD ($)</option>
          </select>
        </div>
      </div>
      <nav className="site-nav py-2" aria-label="Main">
        <div className="container d-flex flex-wrap align-items-center gap-2 gap-lg-4">
          <Link className="brand me-auto me-md-0" to="/">
            <i className="fa-solid fa-bag-shopping me-2" aria-hidden="true" />StorePilot
          </Link>
          <div className="search"><SearchBox /></div>
          <ul className="list-unstyled d-flex align-items-center gap-1 mb-0">
            <Menu label="Account" icon="fa-user" links={loggedIn ? SIGNED_IN : VISITOR}
              main={loggedIn ? null : ['/login', 'Sign in']} />
            {hasShop && <Menu label="Vendor" icon="fa-store" links={VENDOR} />}
            <Menu label="Help" icon="fa-circle-question" links={HELP} main={['/contact', 'Contact us']} />
            <li>
              <Link className="cart-link" to="/cart">
                <i className="fa-solid fa-cart-shopping" aria-hidden="true" />
                <span className="d-none d-md-inline">Cart</span><span className="visually-hidden d-md-none">Cart</span>
                {count > 0 && (
                  <span className="badge rounded-pill text-bg-danger">
                    {count}<span className="visually-hidden"> {count === 1 ? 'item' : 'items'}</span>
                  </span>
                )}
              </Link>
            </li>
          </ul>
        </div>
      </nav>
      <CategoryBar />
      <span id="content" />
    </header>
  )
}

export default StoreHeader
