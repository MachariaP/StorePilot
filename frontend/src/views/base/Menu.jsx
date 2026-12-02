import { Link } from 'react-router-dom'

// A drop-down that works with the keyboard: it opens like any disclosure and closes when focus leaves
const Menu = ({ label, icon, links, onNavigate }) => (
  <li className="nav-item dropdown">
    <details onBlur={(event) => { if (!event.currentTarget.contains(event.relatedTarget)) event.currentTarget.open = false }}>
      <summary className="nav-link dropdown-toggle" tabIndex={0}>
        <i className={`fa-solid ${icon} me-2`} aria-hidden="true" />{label}
      </summary>
      <ul className="dropdown-menu dropdown-menu-end">
        {links.map(([to, text]) => (
          <li key={to}>
            <Link className="dropdown-item" to={to} onClick={(event) => {
              event.currentTarget.closest('details').open = false
              onNavigate?.()
            }}>{text}</Link>
          </li>
        ))}
      </ul>
    </details>
  </li>
)

export default Menu
