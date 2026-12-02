import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchCart } from '../../utils/cartApi'
import CartLine from './CartLine'

export const CartView = ({ lines }) => {
  if (lines.length === 0) {
    return <p>Your cart is empty. <Link to="/">Browse products</Link></p>
  }
  return <ul className="list-group">{lines.map((line) => <CartLine key={line.id} line={line} />)}</ul>
}

const Cart = () => {
  const [cart, setCart] = useState({ loading: true })

  const load = useCallback(
    () =>
      fetchCart()
        .then((lines) => setCart({ lines }))
        .catch((error) => setCart({ error })),
    [],
  )

  useEffect(() => {
    load()
  }, [load])

  return (
    <main className="container py-4 flex-grow-1">
      <h1 className="h3 mb-4">Your cart</h1>
      {cart.loading && <p role="status">Loading your cart…</p>}
      {cart.error && <p role="alert" className="alert alert-danger">Could not load your cart.</p>}
      {cart.lines && <CartView lines={cart.lines} />}
    </main>
  )
}

export default Cart
