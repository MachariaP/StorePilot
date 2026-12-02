import dayjs from 'dayjs'
import { useCurrencyStore } from '../../store/currency'
import { money } from '../../utils/money'
import useGet from '../../utils/useGet'
import Loaded from '../Loaded'
import StatCards from '../StatCards'

export const PayoutView = ({ data }) => {
  const currency = useCurrencyStore((state) => state.currency)
  return (
    <>
      <StatCards stats={[['Waiting for delivery', money(data.waiting, currency)], ['Ready to be paid', money(data.ready, currency)]]} />
      <p className="text-secondary">Money becomes ready once your items are marked delivered.</p>
      {data.history.length === 0 ? <p>No payouts yet.</p> : (
        <table className="table">
          <thead><tr><th>Date</th><th>Status</th><th>Reference</th><th className="text-end">Amount</th></tr></thead>
          <tbody>
            {data.history.map((payout) => (
              <tr key={payout.id}>
                <td>{dayjs(payout.date).format('D MMM YYYY')}</td>
                <td>{payout.status === 'paid' ? 'Sent' : 'Being sent'}</td>
                <td>{payout.reference}</td>
                <td className="text-end">{money(payout.amount, currency)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  )
}

const Payouts = () => {
  const payouts = useGet('vendor/payouts/', { auth: true })

  return (
    <>
      <h1 className="h3 mb-3">Payouts</h1>
      <Loaded result={payouts} what="your payouts">{(data) => <PayoutView data={data} />}</Loaded>
    </>
  )
}

export default Payouts
