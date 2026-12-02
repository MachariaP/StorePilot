import { useState } from 'react'
import { useCountryStore } from '../../store/country'
import { addToCart } from '../../utils/addToCart'

const AddToCart = ({ product, choice }) => {
  const country = useCountryStore((state) => state.country)
  const [result, setResult] = useState({})
  const [busy, setBusy] = useState(false)

  const add = async (event) => {
    event.preventDefault()
    setBusy(true)
    setResult({})
    setResult(await addToCart(product.id, choice, country))
    setBusy(false)
  }

  return (
    <div className="mb-3">
      <button type="button" className="btn btn-primary" disabled={busy || !product.in_stock} onClick={add}>
        {busy ? (
          <><span className="spinner-border spinner-border-sm me-2" aria-hidden="true" />Adding…</>
        ) : (
          <><i className="fa-solid fa-cart-plus me-2" aria-hidden="true" />{product.in_stock ? 'Add to cart' : 'Out of stock'}</>
        )}
      </button>
      <p role="status" className={`small mt-2 mb-0 ${result.error ? 'text-danger' : 'text-success'}`}>
        {result.error ?? result.message}
      </p>
    </div>
  )
}

export default AddToCart
