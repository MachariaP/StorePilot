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
  ['payouts', 'Payouts', 'fa-money-bill-transfer'],
  // vendor links
]

const VendorLayout = () => (
  <main className="container py-4 flex-grow-1">
    <div className="row g-4">
      <nav className="col-md-3 d-print-none" aria-label="My shop">
        <div className="side side-dark">
          {LINKS.map(([to, label, icon]) => (
            <NavLink to={`/vendor/${to}`} key={to} end={to === 'products'}>
              <i className={`fa-solid ${icon} fa-fw`} aria-hidden="true" />{label}
            </NavLink>
          ))}
        </div>
      </nav>
      <div className="col-md-9"><Outlet /></div>
    </div>
  </main>
)

export default VendorLayout
