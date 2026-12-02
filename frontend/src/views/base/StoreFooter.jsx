import { Link } from 'react-router-dom'
import { useAuthStore } from '../../store/auth'

const Column = ({ title, links }) => (
  <div className="col-6 col-md-3">
    <h2>{title}</h2>
    <ul className="list-unstyled small mb-0">
      {links.map(([to, text]) => <li className="mb-1" key={to}><Link to={to}>{text}</Link></li>)}
    </ul>
  </div>
)

// Only pages that exist are linked
const StoreFooter = () => {
  const loggedIn = useAuthStore((state) => state.isLoggedIn())
  const hasShop = useAuthStore((state) => state.allUserData?.vendor_id > 0)

  return (
    <footer className="d-print-none site-footer py-5 mt-auto">
      <div className="container">
        <div className="row g-4">
          <div className="col-md-3">
            <h2>StorePilot</h2>
            <p className="small mb-0" style={{ maxWidth: '26rem' }}>
              A marketplace of independent shops. Prices are in Kenyan shillings; pay by M-Pesa or card.
            </p>
          </div>
          <Column title="Shop" links={[['/products', 'All products'], ['/search', 'Search'], ['/cart', 'Your cart'], ['/sell', 'Sell on StorePilot']]} />
          <Column title="Account" links={loggedIn
            ? [['/customer/orders', 'Orders'], ['/customer/wishlist', 'Wishlist'], ['/customer/settings', 'Settings'],
              ...(hasShop ? [['/vendor/dashboard', 'My shop']] : [])]
            : [['/login', 'Log in'], ['/register', 'Register'], ['/forgot-password', 'Forgot password']]} />
          <Column title="Help" links={[['/help', 'Help'], ['/contact', 'Contact us'], ['/about', 'About'],
            ['/terms', 'Terms'], ['/privacy', 'Privacy'], ['/returns', 'Returns']]} />
        </div>
        <p className="small border-top border-secondary pt-3 mt-4 mb-0">© {new Date().getFullYear()} StorePilot</p>
      </div>
    </footer>
  )
}

export default StoreFooter
