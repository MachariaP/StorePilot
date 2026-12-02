import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuthStore } from '../../store/auth'
import { createReview } from '../../utils/createReview'

const EMPTY = { rating: '', review: '' }

const ReviewForm = ({ productId }) => {
  const signedIn = useAuthStore((state) => state.allUserData !== null)
  const [values, setValues] = useState(EMPTY)
  const [result, setResult] = useState({})
  const [busy, setBusy] = useState(false)
  const change = ({ target }) => setValues((old) => ({ ...old, [target.name]: target.value }))

  if (!signedIn) return <p><Link to="/login">Log in</Link> to write a review.</p>

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    const answer = await createReview(productId, values)
    setResult(answer)
    if (answer.message) setValues(EMPTY)
    setBusy(false)
  }

  return (
    <form className="mb-3" onSubmit={submit}>
      <label className="form-label" htmlFor="rating">Your rating</label>
      <select className="form-select mb-2" id="rating" name="rating" required value={values.rating} onChange={change}>
        <option value="">Choose…</option>
        {[5, 4, 3, 2, 1].map((n) => <option key={n} value={n}>{n} star{n > 1 ? 's' : ''}</option>)}
      </select>
      <label className="form-label" htmlFor="review">Your review</label>
      <textarea className="form-control mb-2" id="review" name="review" rows="3" maxLength="2000" required
        value={values.review} onChange={change} />
      <button type="submit" className="btn btn-primary" disabled={busy}>{busy ? 'Sending…' : 'Submit review'}</button>
      {result.message && <p role="status" className="alert alert-success mt-2 mb-0">{result.message}</p>}
      {result.error && <p role="alert" className="alert alert-danger mt-2 mb-0">{result.error}</p>}
    </form>
  )
}

export default ReviewForm
