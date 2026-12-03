import { NavLink, useLocation } from 'react-router-dom'
import { useAuthStore } from '../../store/auth'
import { useCartStore } from '../../store/cart'

// The main places, within reach of a thumb. Product pages show their buy bar here instead.
const BottomNav = () => {
  const loggedIn = useAuthStore((state) => state.isLoggedIn())
  const count = useCartStore((state) => state.count)
  if (useLocation().pathname.startsWith('/detail/')) return null
  const places = [
    ['/', 'fa-house', 'Home'], ['/products', 'fa-border-all', 'Shop'], ['/search', 'fa-magnifying-glass', 'Search'],
    ['/cart', 'fa-cart-shopping', 'Cart'], [loggedIn ? '/customer/account' : '/login', 'fa-user', 'Account'],
  ]
  return (
    <nav className="bottom-nav d-md-none" aria-label="Quick links">
      {places.map(([to, icon, label]) => (
        <NavLink key={label} to={to} end={to === '/'}>
          <i className={`fa-solid ${icon}`} aria-hidden="true" />{label}
          {to === '/cart' && count > 0 && (
            <span className="badge rounded-pill text-bg-danger">{count}<span className="visually-hidden"> items</span></span>
          )}
        </NavLink>
      ))}
    </nav>
  )
}

export default BottomNav
