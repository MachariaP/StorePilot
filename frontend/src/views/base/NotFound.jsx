import { Link } from 'react-router-dom'

const NotFound = () => (
  <main className="container py-5 flex-grow-1 text-center">
    <h1 className="h3">Page not found</h1>
    <p>The address may be mistyped, or the page has moved.</p>
    <Link className="btn btn-primary" to="/">Browse products</Link>
  </main>
)

export default NotFound
