import { NavLink, Outlet } from 'react-router-dom'
import useGet from '../../utils/useGet'

export const LINKS = [
  ['account', 'Account', 'fa-user'],
  ['orders', 'Orders', 'fa-bag-shopping'],
  ['wishlist', 'Wishlist', 'fa-heart'],
  ['notifications', 'Notifications', 'fa-bell'],
  ['settings', 'Settings', 'fa-gear'],
]

export const ProfileBadge = ({ profile }) => (
  <div className="text-center mb-3">
    {profile.image && (
      <img src={profile.image} alt="" width="96" height="96" className="rounded-circle d-block mx-auto mb-2"
        style={{ objectFit: 'cover' }} onError={(event) => { event.currentTarget.hidden = true }} />
    )}
    <strong className="d-block">{profile.full_name}</strong>
    <span className="small text-secondary">{profile.user.email}</span>
  </div>
)

const CustomerLayout = () => {
  const profile = useGet('user/profile/', { auth: true })

  return (
    <main className="container py-4 flex-grow-1">
      <div className="row g-4">
        <nav className="col-md-3 d-print-none" aria-label="My account">
          {profile.data && <ProfileBadge profile={profile.data} />}
          {profile.error && <p role="alert" className="small text-danger">Could not load your profile.</p>}
          <div className="list-group">
            {LINKS.map(([to, label, icon]) => (
              <NavLink className="list-group-item list-group-item-action" to={`/customer/${to}`} key={to}>
                <i className={`fa-solid ${icon} fa-fw me-2`} aria-hidden="true" />{label}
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
