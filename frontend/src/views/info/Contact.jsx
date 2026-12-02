import { useState } from 'react'
import apiInstance from '../../utils/axios'
import { errorText } from '../../utils/errorText'
import usePageMeta from '../../utils/usePageMeta'

const EMPTY = { name: '', email: '', message: '' }

const Contact = () => {
  const [values, setValues] = useState(EMPTY)
  const [result, setResult] = useState({})
  const [busy, setBusy] = useState(false)
  const change = ({ target }) => setValues((old) => ({ ...old, [target.name]: target.value }))
  usePageMeta('Contact us')

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    try {
      const { data } = await apiInstance.post('contact/', values)
      setResult({ message: data.message })
      setValues(EMPTY)
    } catch (error) {
      const detail = error.response && error.response.status !== 500 ? error.response.data : null
      setResult({ error: detail ? errorText(detail.detail ?? detail) : 'Could not send your message.' })
    }
    setBusy(false)
  }

  return (
    <main className="container py-5 flex-grow-1" style={{ maxWidth: '36rem' }}>
      <h1 className="h2 mb-3">Contact us</h1>
      <form onSubmit={submit}>
        <label className="form-label w-100">Your name
          <input className="form-control mt-1" name="name" autoComplete="name" maxLength="100" required value={values.name} onChange={change} />
        </label>
        <label className="form-label w-100">Your email
          <input className="form-control mt-1" name="email" type="email" autoComplete="email" required value={values.email} onChange={change} />
        </label>
        <label className="form-label w-100">Message
          <textarea className="form-control mt-1" name="message" rows="5" maxLength="3000" required value={values.message} onChange={change} />
        </label>
        {result.message && <p role="status" className="alert alert-success">{result.message}</p>}
        {result.error && <p role="alert" className="alert alert-danger">{result.error}</p>}
        <button type="submit" className="btn btn-primary" disabled={busy}>{busy ? 'Sending…' : 'Send message'}</button>
      </form>
    </main>
  )
}

export default Contact
