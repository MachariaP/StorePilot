import { useEffect, useState } from 'react'
import { useCountryStore } from '../../store/country'
import { addToCart } from '../../utils/addToCart'
import { notify } from '../../utils/toast'

const AddToCart = ({ product, choice, small = false }) => {
  const country = useCountryStore((state) => state.country)
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)
  const [added, setAdded] = useState(false)
  useEffect(() => {
    if (!added) return undefined
    const timer = setTimeout(() => setAdded(false), 2500)
    return () => clearTimeout(timer)
  }, [added])

  const add = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError(null)
    const result = await addToCart(product.id, choice, country)
    if (result.error) setError(result.error)
    else {
      setAdded(true)
      notify(result.message)
    }
    setBusy(false)
  }

  return (
    <div className="mb-3">
      <button type="button" className={`btn btn-primary${small ? ' btn-sm' : ''}`} disabled={busy || !product.in_stock} onClick={add}>
        {busy ? (
          <><span className="spinner-border spinner-border-sm me-2" aria-hidden="true" />Adding…</>
        ) : added ? (
          <><i className="fa-solid fa-check me-2" aria-hidden="true" />Added to cart</>
        ) : (
          <><i className="fa-solid fa-cart-plus me-2" aria-hidden="true" />{product.in_stock ? 'Add to cart' : 'Out of stock'}</>
        )}
      </button>
      {error && <p role="alert" className="small mt-2 mb-0 text-danger">{error}</p>}
    </div>
  )
}

export default AddToCart
