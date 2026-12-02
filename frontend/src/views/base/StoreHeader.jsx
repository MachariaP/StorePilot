import { useState } from 'react'
import { Link, NavLink } from 'react-router-dom'
import { useAuthStore } from '../../store/auth'

const StoreHeader = () => {
  const loggedIn = useAuthStore((state) => state.isLoggedIn())
  const [open, setOpen] = useState(false)
  const close = () => setOpen(false)
  const links = loggedIn
    ? [['/logout', 'Log out', 'fa-right-from-bracket']]
    : [['/login', 'Log in', 'fa-right-to-bracket'], ['/register', 'Register', 'fa-user-plus']]

  return (
    <header>
      <nav className="navbar navbar-expand-md navbar-dark bg-dark" aria-label="Main">
        <div className="container">
          <Link className="navbar-brand" to="/" onClick={close}>StorePilot</Link>
          <button type="button" className="navbar-toggler" aria-expanded={open} aria-controls="main-menu"
            aria-label="Toggle menu" onClick={() => setOpen(!open)}>
            <span className="navbar-toggler-icon" />
          </button>
          <div id="main-menu" className={`collapse navbar-collapse${open ? ' show' : ''}`}>
            <ul className="navbar-nav ms-auto">
              {links.map(([to, label, icon]) => (
                <li className="nav-item" key={to}>
                  <NavLink className="nav-link" to={to} onClick={close}>
                    <i className={`fa-solid ${icon} me-2`} aria-hidden="true" />{label}
                  </NavLink>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </nav>
    </header>
  )
}

export default StoreHeader
