import useGet from '../../utils/useGet'
import Loaded from '../Loaded'
import StatCards from '../StatCards'

export const CouponTable = ({ coupons }) => (
  <>
    <StatCards stats={[['Coupons', coupons.length], ['Active', coupons.filter((coupon) => coupon.active).length]]} />
    {coupons.length === 0 ? <p>No coupons yet.</p> : (
      <table className="table align-middle">
        <thead><tr><th>Code</th><th className="text-end">Discount</th><th>Status</th></tr></thead>
        <tbody>
          {coupons.map((coupon) => (
            <tr key={coupon.id}>
              <th scope="row">{coupon.code}</th>
              <td className="text-end">{coupon.discount}%</td>
              <td>{coupon.active ? 'Active' : 'Off'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    )}
  </>
)

const Coupons = () => {
  const coupons = useGet('vendor/coupons/', { auth: true })

  return (
    <>
      <h1 className="h3 mb-3">Coupons</h1>
      <Loaded result={coupons} what="your coupons">{(data) => <CouponTable coupons={data} />}</Loaded>
    </>
  )
}

export default Coupons
