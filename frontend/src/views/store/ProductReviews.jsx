import dayjs from 'dayjs'
import useGet from '../../utils/useGet'
import ReviewForm from './ReviewForm'

export const ReviewList = ({ reviews }) => {
  if (reviews.length === 0) return <p className="text-secondary">No reviews yet.</p>
  return (
    <ul className="list-unstyled">
      {reviews.map((item) => (
        <li className="border rounded p-3 mb-2 d-flex gap-3" key={item.id}>
          {item.profile?.image && (
            <img src={item.profile.image} alt="" width="48" height="48" className="rounded-circle"
              onError={(event) => { event.currentTarget.hidden = true }} />
          )}
          <div>
            <strong>{item.profile?.full_name || 'A shopper'}</strong>
            <span className="small text-secondary ms-2">{dayjs(item.date).format('D MMMM YYYY')}</span>
            <div className="text-warning" role="img" aria-label={`${item.rating} out of 5 stars`}>
              {'★'.repeat(item.rating)}{'☆'.repeat(5 - item.rating)}
            </div>
            <p className="mb-0" style={{ whiteSpace: 'pre-line' }}>{item.review}</p>
            {item.reply && <p className="mb-0 mt-2 ps-3 border-start"><strong>Shop’s reply:</strong> {item.reply}</p>}
          </div>
        </li>
      ))}
    </ul>
  )
}

const ProductReviews = ({ productId }) => {
  const reviews = useGet(`reviews/${productId}/`)

  return (
    <section className="mt-4" aria-labelledby="reviews">
      <h2 className="h5" id="reviews">Reviews</h2>
      <ReviewForm productId={productId} />
      {reviews.loading && <p role="status">Loading reviews…</p>}
      {reviews.error && <p role="alert" className="alert alert-danger">Could not load the reviews.</p>}
      {reviews.data && <ReviewList reviews={reviews.data} />}
    </section>
  )
}

export default ProductReviews
