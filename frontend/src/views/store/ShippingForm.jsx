import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useCountryStore } from '../../store/country'
import { createOrder } from '../../utils/createOrder'
import { notify } from '../../utils/toast'
import { StepTitle } from './Steps'

const GROUPS = [
  ['Contact information', [
    ['full_name', 'Full name', 'text', 'name'],
    ['email', 'Email', 'email', 'email'],
    ['mobile', 'Mobile number', 'tel', 'tel'],
  ]],
  ['Delivery address', [
    ['address', 'Address', 'text', 'street-address'],
    ['city', 'City or town', 'text', 'address-level2'],
    ['state', 'County or state', 'text', 'address-level1'],
    ['country', 'Country', 'text', 'country-name'],
  ]],
]

const ShippingForm = () => {
  const navigate = useNavigate()
  const country = useCountryStore((state) => state.country)
  const [details, setDetails] = useState({
    full_name: '', email: '', mobile: '', address: '', city: '', state: '', country,
  })
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)
  const change = ({ target }) => setDetails((old) => ({ ...old, [target.name]: target.value }))

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError(null)
    const result = await createOrder(details)
    if (result.orderId) {
      notify('Order created')
      return navigate(`/checkout/${result.orderId}`)
    }
    setError(result.error)
    setBusy(false)
  }

  return (
    <form id="delivery" onSubmit={submit}>
      <StepTitle number="2">Where it goes</StepTitle>
      {GROUPS.map(([legend, fields]) => (
        <fieldset className="mb-4" key={legend}>
          <legend className="h6">{legend}</legend>
          <div className="row g-3">
            {fields.map(([name, label, type, autoComplete]) => (
              <label className="form-label col-md-6 mb-0" key={name}>
                {label}
                <input className="form-control mt-1" name={name} type={type} autoComplete={autoComplete} required
                  value={details[name]} onChange={change} />
              </label>
            ))}
          </div>
        </fieldset>
      ))}
      {error && <p role="alert" className="alert alert-danger">{error}</p>}
      <button type="submit" className="btn btn-primary" disabled={busy}>
        {busy ? 'Creating order…' : 'Proceed to checkout'}
      </button>
    </form>
  )
}

export default ShippingForm
