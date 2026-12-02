import { useState } from 'react'
import { send } from '../../utils/send'
import { notify } from '../../utils/toast'
import useGet from '../../utils/useGet'
import Loaded from '../Loaded'

export const ReviewReply = ({ review, onSaved }) => {
  const [reply, setReply] = useState(review.reply ?? '')
  const [error, setError] = useState(null)

  const submit = async (event) => {
    event.preventDefault()
    setError(null)
    const result = await send('patch', `vendor/reviews/${review.id}/`, { reply })
    if (result.error) return setError(result.error)
    notify('Reply saved')
    onSaved?.()
  }

  return (
    <li className="list-group-item">
      <strong>{review.product}</strong> · {review.rating}/5 · {review.writer}
      {!review.active && <span className="badge text-bg-secondary ms-2">Awaiting approval</span>}
      <p className="mb-2">{review.review}</p>
      <form className="d-flex gap-2" onSubmit={submit}>
        <input className="form-control" aria-label={`Reply to ${review.writer}`} maxLength="2000" value={reply}
          onChange={(event) => setReply(event.target.value)} />
        <button type="submit" className="btn btn-primary">Reply</button>
      </form>
      {error && <p role="alert" className="small text-danger mb-0 mt-1">{error}</p>}
    </li>
  )
}

const Reviews = () => {
  const reviews = useGet('vendor/reviews/', { auth: true })

  return (
    <>
      <h1 className="h3 mb-3">Reviews</h1>
      <Loaded result={reviews} what="your reviews">
        {(data) => (data.length === 0 ? <p>No reviews yet.</p> : (
          <ul className="list-group">
            {data.map((review) => <ReviewReply key={review.id} review={review} onSaved={reviews.reload} />)}
          </ul>
        ))}
      </Loaded>
    </>
  )
}

export default Reviews
