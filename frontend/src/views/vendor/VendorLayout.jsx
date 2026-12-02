import { NavLink, Outlet } from 'react-router-dom'

export const LINKS = [
  ['dashboard', 'Dashboard', 'fa-gauge'],
  ['products', 'Products', 'fa-box'],
  ['orders', 'Orders', 'fa-bag-shopping'],
  ['earnings', 'Earnings', 'fa-sack-dollar'],
  ['reviews', 'Reviews', 'fa-star'],
  ['coupons', 'Coupons', 'fa-ticket'],
  ['notifications', 'Notifications', 'fa-bell'],
  ['profile', 'Profile', 'fa-user'],
  ['shop', 'Shop settings', 'fa-gear'],
  ['products/new', 'Add product', 'fa-plus'],
  // vendor links
]

const VendorLayout = () => (
  <main className="container py-4 flex-grow-1">
    <div className="row g-4">
      <nav className="col-md-3 d-print-none" aria-label="My shop">
        <div className="list-group">
          {LINKS.map(([to, label, icon]) => (
            <NavLink className="list-group-item list-group-item-action" to={`/vendor/${to}`} key={to}>
              <i className={`fa-solid ${icon} fa-fw me-2`} aria-hidden="true" />{label}
            </NavLink>
          ))}
        </div>
      </nav>
      <div className="col-md-9"><Outlet /></div>
    </div>
  </main>
)

export default VendorLayout
