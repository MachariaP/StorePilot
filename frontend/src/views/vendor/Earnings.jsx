import { useCurrencyStore } from '../../store/currency'
import { money } from '../../utils/money'
import useGet from '../../utils/useGet'
import LineChart from '../LineChart'
import Loaded from '../Loaded'
import StatCards from '../StatCards'

export const EarningsView = ({ data }) => {
  const currency = useCurrencyStore((state) => state.currency)
  return (
    <>
      <StatCards stats={[['Last 30 days', money(data.last_30_days, currency)], ['All time', money(data.total, currency)]]} />
      <LineChart title="Items sold by month" rows={[...data.months].reverse().map((row) => [row.month, row.sales])} />
      <table className="table">
        <thead><tr><th>Month</th><th className="text-end">Items sold</th><th className="text-end">Earned</th></tr></thead>
        <tbody>
          {data.months.map((row) => (
            <tr key={row.month}>
              <th scope="row">{row.month}</th><td className="text-end">{row.sales}</td>
              <td className="text-end">{money(row.total, currency)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  )
}

const Earnings = () => {
  const earnings = useGet('vendor/earnings/', { auth: true })

  return (
    <>
      <h1 className="h3 mb-3">Earnings</h1>
      <Loaded result={earnings} what="your earnings">{(data) => <EarningsView data={data} />}</Loaded>
    </>
  )
}

export default Earnings
