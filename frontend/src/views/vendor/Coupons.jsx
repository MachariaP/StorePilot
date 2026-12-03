import { useState } from 'react'
import { Link } from 'react-router-dom'
import { send } from '../../utils/send'
import { notify } from '../../utils/toast'
import useGet from '../../utils/useGet'
import Loaded from '../Loaded'
import StatCards from '../StatCards'
import CouponForm from './CouponForm'

export const CouponTable = ({ coupons, onDelete }) => (
  <>
    <StatCards stats={[['Coupons', coupons.length], ['Active', coupons.filter((coupon) => coupon.active).length]]} />
    {coupons.length === 0 ? <p>No coupons yet.</p> : (
      <table className="table align-middle">
        <thead><tr><th>Code</th><th className="text-end">Discount</th><th>Status</th><th /></tr></thead>
        <tbody>
          {coupons.map((coupon) => (
            <tr key={coupon.id}>
              <th scope="row"><Link to={`/vendor/coupons/${coupon.id}`}>{coupon.code}</Link></th>
              <td className="text-end">{coupon.discount}%</td>
              <td>{coupon.active ? 'Active' : 'Off'}{coupon.expires && `, until ${coupon.expires}`}</td>
              <td className="text-end">
                <button type="button" className="btn btn-sm btn-outline-danger" aria-label={`Delete ${coupon.code}`}
                  onClick={() => onDelete?.(coupon)}>
                  <i className="fa-solid fa-trash" aria-hidden="true" />
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    )}
  </>
)

const Coupons = () => {
  const coupons = useGet('vendor/coupons/', { auth: true })
  const [error, setError] = useState(null)

  const remove = async (coupon) => {
    if (!window.confirm(`Delete the coupon ${coupon.code}?`)) return
    const result = await send('delete', `vendor/coupons/${coupon.id}/`, undefined, 'Could not delete the coupon.')
    setError(result.error)
    if (!result.error) {
      notify('Coupon deleted')
      coupons.reload()
    }
  }

  return (
    <>
      <h1 className="h3 mb-3">Coupons</h1>
      <h2 className="h6">New coupon</h2>
      <CouponForm onSaved={coupons.reload} />
      {error && <p role="alert" className="alert alert-danger">{error}</p>}
      <Loaded result={coupons} what="your coupons">{(data) => <CouponTable coupons={data} onDelete={remove} />}</Loaded>
    </>
  )
}

export default Coupons
