import { useState } from 'react'
import { send } from '../../utils/send'
import { notify } from '../../utils/toast'

// One setting for all of this shop's lines in the order
const DeliveryForm = ({ order, onSaved }) => {
  const [first = {}] = order.items
  const [values, setValues] = useState({
    delivery_status: first.delivery_status ?? 'pending', courier: first.courier ?? '', tracking_number: first.tracking_number ?? '',
  })
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)
  const change = ({ target }) => setValues((old) => ({ ...old, [target.name]: target.value }))

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    const result = await send('patch', `vendor/orders/${order.oid}/`, values, 'Could not update the delivery.')
    setBusy(false)
    setError(result.error)
    if (result.error) return
    notify('Delivery updated')
    onSaved?.()
  }

  return (
    <form className="row g-2 align-items-end" onSubmit={submit}>
      <h2 className="h5 col-12 mb-0">Delivery</h2>
      <label className="col-sm-3">Status
        <select className="form-select mt-1" name="delivery_status" value={values.delivery_status} onChange={change}>
          <option value="pending">Pending</option>
          <option value="shipped">Shipped</option>
          <option value="delivered">Delivered</option>
        </select>
      </label>
      <label className="col-sm-3">Courier
        <input className="form-control mt-1" name="courier" maxLength="100" value={values.courier} onChange={change} />
      </label>
      <label className="col-sm-4">Tracking number
        <input className="form-control mt-1" name="tracking_number" maxLength="100" value={values.tracking_number} onChange={change} />
      </label>
      <div className="col-sm-2"><button type="submit" className="btn btn-primary" disabled={busy}>Save</button></div>
      {error && <p role="alert" className="alert alert-danger mb-0">{error}</p>}
    </form>
  )
}

export default DeliveryForm
