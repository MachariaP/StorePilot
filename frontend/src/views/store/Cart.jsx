import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchCart } from '../../utils/cartApi'
import CartLine from './CartLine'
import CartSummary from './CartSummary'
import ShippingForm from './ShippingForm'
import Steps, { StepTitle } from './Steps'
import TotalBar from './TotalBar'
import usePageMeta from '../../utils/usePageMeta'

export const CartView = ({ lines, totals, onChange }) => {
  if (lines.length === 0) {
    return <p>Your cart is empty. <Link to="/">Browse products</Link></p>
  }
  return (
    <div className="row g-4">
      <div className="col-lg-8">
        <StepTitle number="1">Your items</StepTitle>
        <ul className="list-group list-group-flush mb-4">
          {lines.map((line) => <CartLine key={line.id} line={line} onChange={onChange} />)}
        </ul>
        <ShippingForm />
      </div>
      <div className="col-lg-4"><div className="stays-visible"><CartSummary totals={totals} /></div></div>
      <TotalBar total={totals.total} href="#delivery" action="Delivery details" />
    </div>
  )
}

const Cart = () => {
  const [cart, setCart] = useState({ loading: true })
  usePageMeta('Your cart')

  const load = useCallback(
    () =>
      fetchCart()
        .then(setCart)
        .catch((error) => setCart({ error })),
    [],
  )

  useEffect(() => {
    load()
  }, [load])

  return (
    <main className="container py-4 flex-grow-1">
      <h1 className="h3 mb-3">Your cart</h1>
      <Steps current={1} />
      {cart.loading && <p role="status">Loading your cart…</p>}
      {cart.error && <p role="alert" className="alert alert-danger">Could not load your cart.</p>}
      {cart.lines && <CartView lines={cart.lines} totals={cart.totals} onChange={load} />}
    </main>
  )
}

export default Cart
