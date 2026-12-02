import { useParams } from 'react-router-dom'

const Checkout = () => {
  const { orderId } = useParams()
  return (
    <main className="container py-4 flex-grow-1">
      <h1 className="h3">Checkout</h1>
      <p>Order {orderId}</p>
    </main>
  )
}

export default Checkout
