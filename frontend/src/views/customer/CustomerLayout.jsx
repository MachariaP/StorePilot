import { useEffect } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router-dom'
import useGet from '../../utils/useGet'

export const LINKS = [
  ['account', 'Account', 'fa-user'],
  ['orders', 'Orders', 'fa-bag-shopping'],
  ['wishlist', 'Wishlist', 'fa-heart'],
  ['notifications', 'Notifications', 'fa-bell'],
  ['settings', 'Settings', 'fa-gear'],
]

export const ProfileBadge = ({ profile }) => (
  <div className="side text-center mb-3 py-3">
    {profile.image && (
      <img src={profile.image} alt="" width="96" height="96" className="rounded-circle mb-2"
        style={{ objectFit: 'cover' }} onError={(event) => { event.currentTarget.hidden = true }} />
    )}
    <strong className="d-block">{profile.full_name}</strong>
    <span className="small text-secondary d-block">{profile.user.email}</span>
    <Link className="small" to="/customer/settings">Edit profile</Link>
  </div>
)

const CustomerLayout = () => {
  const profile = useGet('user/profile/', { auth: true })
  const summary = useGet('customer/summary/', { auth: true })
  const { pathname } = useLocation()
  const recount = summary.reload
  useEffect(() => {
    recount() // numbers may have changed on the page just left
  }, [pathname, recount])

  return (
    <main className="container py-4 flex-grow-1">
      <div className="row g-4">
        <nav className="col-md-3 d-print-none" aria-label="My account">
          {profile.data && <ProfileBadge profile={profile.data} />}
          {profile.error && <p role="alert" className="small text-danger">Could not load your profile.</p>}
          <div className="side">
            {LINKS.map(([to, label, icon]) => (
              <NavLink to={`/customer/${to}`} key={to}>
                <i className={`fa-solid ${icon} fa-fw`} aria-hidden="true" />{label}
                {summary.data?.[to] > 0 && <span className="badge rounded-pill text-bg-secondary ms-auto">{summary.data[to]}</span>}
              </NavLink>
            ))}
          </div>
        </nav>
        <div className="col-md-9"><Outlet context={profile} /></div>
      </div>
    </main>
  )
}

export default CustomerLayout
