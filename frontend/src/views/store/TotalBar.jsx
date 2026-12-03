import { useCurrencyStore } from '../../store/currency'
import { money } from '../../utils/money'

// On phones the total stays on screen, above the bottom links, with a way to the next step
const TotalBar = ({ total, href, action }) => {
  const currency = useCurrencyStore((state) => state.currency)
  return (
    <div className="action-bar d-md-none">
      <div><span className="small text-secondary d-block">Total</span><strong>{money(total, currency)}</strong></div>
      <a className="btn btn-primary" href={href}>{action}</a>
    </div>
  )
}

export default TotalBar
