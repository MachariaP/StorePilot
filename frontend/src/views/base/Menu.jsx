import { Link } from 'react-router-dom'

const close = (event) => {
  event.currentTarget.closest('details').open = false
}

// A drop-down that works with the keyboard: it opens like any disclosure and closes when focus leaves
const Menu = ({ label, icon, links, main, onNavigate }) => {
  const go = (event) => {
    close(event)
    onNavigate?.()
  }
  return (
    <li className="dropdown position-relative">
      <details onBlur={(event) => { if (!event.currentTarget.contains(event.relatedTarget)) event.currentTarget.open = false }}
        onKeyDown={(event) => {
          if (event.key !== 'Escape') return
          event.currentTarget.open = false
          event.currentTarget.querySelector('summary').focus()
        }}>
        <summary tabIndex={0}>
          <i className={`fa-solid ${icon}`} aria-hidden="true" />
          <span className="d-none d-md-inline">{label}</span><span className="visually-hidden d-md-none">{label}</span>
          <i className="fa-solid fa-chevron-down small d-none d-md-inline" aria-hidden="true" />
        </summary>
        <ul className="dropdown-menu">
          {main && <li className="mb-2"><Link className="btn btn-primary w-100" to={main[0]} onClick={go}>{main[1]}</Link></li>}
          {links.map(([to, text, linkIcon]) => (
            <li key={`${to}${text}`}>
              <Link className="dropdown-item" to={to} onClick={go}>
                {linkIcon && <i className={`fa-solid ${linkIcon}`} aria-hidden="true" />}{text}
              </Link>
            </li>
          ))}
        </ul>
      </details>
    </li>
  )
}

export default Menu
