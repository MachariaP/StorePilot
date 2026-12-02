import { useState } from 'react'
import { useCountryStore } from '../../store/country'
import { detectCountry } from '../../utils/detectCountry'

const DeliveryCountry = () => {
  const { country, setCountry } = useCountryStore()
  const [status, setStatus] = useState('')

  const locate = async () => {
    setStatus('Finding your country…')
    try {
      setCountry(await detectCountry())
      setStatus('')
    } catch {
      setStatus('Could not find your location. Please type your country.')
    }
  }

  return (
    <div className="mb-3" style={{ maxWidth: '22rem' }}>
      <label className="form-label d-block mb-1">
        Delivery country
        <input name="country" className="form-control" autoComplete="country-name" value={country}
          onChange={(e) => setCountry(e.target.value)} />
      </label>
      <button type="button" className="btn btn-link btn-sm p-0" onClick={locate}>Use my location</button>
      <div className="form-text">Using your location sends its approximate position to OpenStreetMap.</div>
      <p role="status" className="small mb-0">{status}</p>
    </div>
  )
}

export default DeliveryCountry
