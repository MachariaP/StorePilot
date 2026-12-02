import { Link, useNavigate, useParams } from 'react-router-dom'
import useGet from '../../utils/useGet'
import Loaded from '../Loaded'
import CouponForm from './CouponForm'

const EditCoupon = () => {
  const { couponId } = useParams()
  const navigate = useNavigate()
  const coupon = useGet(`vendor/coupons/${encodeURIComponent(couponId)}/`, { auth: true })

  return (
    <>
      <p><Link to="/vendor/coupons">← All coupons</Link></p>
      <h1 className="h3 mb-3">Edit coupon</h1>
      <Loaded result={coupon} what="the coupon">
        {(data) => <CouponForm coupon={data} onSaved={() => navigate('/vendor/coupons')} />}
      </Loaded>
    </>
  )
}

export default EditCoupon
