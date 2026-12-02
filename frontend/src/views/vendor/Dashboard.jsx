import { useCurrencyStore } from '../../store/currency'
import { money } from '../../utils/money'
import useGet from '../../utils/useGet'
import BarChart from '../BarChart'
import Loaded from '../Loaded'
import StatCards from '../StatCards'

const Dashboard = () => {
  const stats = useGet('vendor/stats/', { auth: true })
  const charts = useGet('vendor/charts/', { auth: true })
  const currency = useCurrencyStore((state) => state.currency)

  return (
    <>
      <h1 className="h3 mb-3">Shop dashboard</h1>
      <Loaded result={stats} what="your figures">
        {(data) => (
          <StatCards stats={[['Products', data.products], ['Paid orders', data.orders], ['Revenue', money(data.revenue, currency)]]} />
        )}
      </Loaded>
      <Loaded result={charts} what="your charts">
        {(data) => (
          <>
            <BarChart title="Paid orders by month" rows={data.orders.map((row) => [row.month, row.count])} />
            <BarChart title="Products added by month" rows={data.products.map((row) => [row.month, row.count])} />
          </>
        )}
      </Loaded>
    </>
  )
}

export default Dashboard
