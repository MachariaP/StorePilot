import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuthStore } from '../../store/auth'
import { notify } from '../../utils/toast'
import { toggleWishlist } from '../../utils/toggleWishlist'

// Pressing adds the product, pressing again removes it
const WishlistButton = ({ product, onChange }) => {
  const signedIn = useAuthStore((state) => state.allUserData !== null)
  const [busy, setBusy] = useState(false)
  if (!signedIn) {
    return (
      <Link className="btn btn-outline-primary btn-sm" to="/login" aria-label={`Log in to save ${product.title}`} title="Log in to save">
        <i className="fa-solid fa-heart" aria-hidden="true" />
      </Link>
    )
  }

  const toggle = async () => {
    setBusy(true)
    const result = await toggleWishlist(product.id)
    setBusy(false)
    if (result.error) return notify(result.error, 'error')
    notify(result.message)
    onChange?.()
  }

  return (
    <button type="button" className="btn btn-outline-primary btn-sm" disabled={busy} onClick={toggle}
      aria-label={`Add or remove ${product.title} from wishlist`} title="Add or remove from wishlist">
      <i className="fa-solid fa-heart" aria-hidden="true" />
    </button>
  )
}

export default WishlistButton
