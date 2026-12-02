import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuthStore } from '../../store/auth'
import { useCartStore } from '../../store/cart'
import { useCurrencyStore } from '../../store/currency'
import CategoryBar from './CategoryBar'
import Menu from './Menu'
import SearchBox from './SearchBox'

const ACCOUNT = [
  ['/customer/account', 'My account'], ['/customer/orders', 'Orders'], ['/customer/wishlist', 'Wishlist'],
  ['/customer/notifications', 'Notifications'], ['/customer/settings', 'Settings'], ['/logout', 'Log out'],
]
const VENDOR = [
  ['/vendor/dashboard', 'Dashboard'], ['/vendor/products', 'Products'], ['/vendor/products/new', 'Add product'],
  ['/vendor/orders', 'Orders'], ['/vendor/earnings', 'Earnings'], ['/vendor/shop', 'Shop settings'],
]

const StoreHeader = () => {
  const loggedIn = useAuthStore((state) => state.isLoggedIn())
  const userId = useAuthStore((state) => state.allUserData?.user_id)
  const hasShop = useAuthStore((state) => state.allUserData?.vendor_id > 0)
  const count = useCartStore((state) => state.count)
  const refresh = useCartStore((state) => state.refresh)
  const [open, setOpen] = useState(false)
  const { currency, setCurrency } = useCurrencyStore()
  const close = () => setOpen(false)
  // Counted on load, and again on log in or out because members also see their own lines
  useEffect(() => {
    refresh()
  }, [refresh, userId])
  return (
    <header className="d-print-none">
      <a className="skip-link" href="#content">Skip to content</a>
      <div className="promo-bar py-1">
        <div className="container d-flex justify-content-between gap-3">
          <Link to="/sell"><i className="fa-solid fa-star me-1" aria-hidden="true" />Sell on StorePilot</Link>
          <span className="d-none d-sm-inline">Pay by M-Pesa or card</span>
          <Link to="/help">Help</Link>
        </div>
      </div>
      <nav className="navbar navbar-expand-lg navbar-light site-nav py-2" aria-label="Main">
        <div className="container">
          <Link className="navbar-brand fw-bold" to="/" onClick={close}>
            <i className="fa-solid fa-bag-shopping me-2" aria-hidden="true" />StorePilot
          </Link>
          <button type="button" className="navbar-toggler" aria-expanded={open} aria-controls="main-menu"
            aria-label="Toggle menu" onClick={() => setOpen(!open)}>
            <span className="navbar-toggler-icon" />
          </button>
          <div id="main-menu" className={`collapse navbar-collapse${open ? ' show' : ''}`}>
            <div className="search mx-lg-4 my-2 my-lg-0"><SearchBox onSearch={close} /></div>
            <div className="ms-lg-auto d-flex flex-column flex-lg-row align-items-lg-center gap-2">
              {loggedIn && (
                <ul className="navbar-nav">
                  <Menu label="Account" icon="fa-user" onNavigate={close} links={ACCOUNT} />
                  {hasShop && <Menu label="Vendor" icon="fa-store" onNavigate={close} links={VENDOR} />}
                </ul>
              )}
              {!loggedIn && (
                <>
                  <Link className="btn btn-sm btn-outline-primary" to="/login" onClick={close}>Log in</Link>
                  <Link className="btn btn-sm btn-primary" to="/register" onClick={close}>Register</Link>
                </>
              )}
              <Link className="btn btn-sm btn-light border" to="/cart" onClick={close}>
                <i className="fa-solid fa-cart-shopping me-2" aria-hidden="true" />Cart
                {count > 0 && (
                  <span className="badge rounded-pill text-bg-danger ms-2">
                    {count}<span className="visually-hidden"> {count === 1 ? 'item' : 'items'}</span>
                  </span>
                )}
              </Link>
              <select className="form-select form-select-sm w-auto" aria-label="Currency"
                value={currency} onChange={(e) => setCurrency(e.target.value)}>
                <option value="KES">KES (KSh)</option>
                <option value="USD">USD ($)</option>
              </select>
            </div>
          </div>
        </div>
      </nav>
      <CategoryBar />
      <span id="content" />
    </header>
  )
}

export default StoreHeader
