import { useState } from 'react'
import { useCountryStore } from '../../store/country'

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

// shortcut: collects details only; the order lectures send them to the server
const ShippingForm = () => {
  const country = useCountryStore((state) => state.country)
  const [details, setDetails] = useState({
    full_name: '', email: '', mobile: '', address: '', city: '', state: '', country,
  })
  const change = ({ target }) => setDetails((old) => ({ ...old, [target.name]: target.value }))

  return (
    <form className="mt-4" onSubmit={(event) => event.preventDefault()}>
      {GROUPS.map(([legend, fields]) => (
        <fieldset className="mb-4" key={legend}>
          <legend className="h5">{legend}</legend>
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
      <button type="submit" className="btn btn-primary" disabled>Checkout is coming soon</button>
    </form>
  )
}

export default ShippingForm
