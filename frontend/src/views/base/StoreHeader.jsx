import { useEffect, useState } from 'react'
import { Link, NavLink } from 'react-router-dom'
import { useAuthStore } from '../../store/auth'
import { useCartStore } from '../../store/cart'
import { useCurrencyStore } from '../../store/currency'
import SearchBox from './SearchBox'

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
  const links = loggedIn
    ? [['/customer/account', 'My account', 'fa-user'], ['/logout', 'Log out', 'fa-right-from-bracket']]
    : [['/login', 'Log in', 'fa-right-to-bracket'], ['/register', 'Register', 'fa-user-plus']]
  if (hasShop) links.unshift(['/vendor/dashboard', 'My shop', 'fa-store'])
  links.unshift(['/cart', 'Cart', 'fa-cart-shopping'])

  return (
    <header className="d-print-none">
      <nav className="navbar navbar-expand-lg navbar-dark bg-dark" aria-label="Main">
        <div className="container">
          <Link className="navbar-brand" to="/" onClick={close}>StorePilot</Link>
          <button type="button" className="navbar-toggler" aria-expanded={open} aria-controls="main-menu"
            aria-label="Toggle menu" onClick={() => setOpen(!open)}>
            <span className="navbar-toggler-icon" />
          </button>
          <div id="main-menu" className={`collapse navbar-collapse${open ? ' show' : ''}`}>
            <SearchBox onSearch={close} />
            <ul className="navbar-nav ms-auto">
              {links.map(([to, label, icon]) => (
                <li className="nav-item" key={to}>
                  <NavLink className="nav-link" to={to} onClick={close}>
                    <i className={`fa-solid ${icon} me-2`} aria-hidden="true" />{label}
                    {to === '/cart' && count > 0 && (
                      <span className="badge rounded-pill text-bg-primary ms-1">
                        {count}<span className="visually-hidden"> {count === 1 ? 'item' : 'items'}</span>
                      </span>
                    )}
                  </NavLink>
                </li>
              ))}
            </ul>
            <select className="form-select form-select-sm w-auto ms-lg-3 my-2 my-lg-0" aria-label="Currency"
              value={currency} onChange={(e) => setCurrency(e.target.value)}>
              <option value="KES">KES (KSh)</option>
              <option value="USD">USD ($)</option>
            </select>
          </div>
        </div>
      </nav>
    </header>
  )
}

export default StoreHeader
