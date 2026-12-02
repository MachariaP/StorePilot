import { Link } from 'react-router-dom'
import { useAuthStore } from '../store/auth'

// Temporary landing page until the shop pages exist
const Dashboard = () => {
  const loggedIn = useAuthStore((state) => state.isLoggedIn())
  const username = useAuthStore((state) => state.user().username)

  return loggedIn ? (
    <main className="container py-5 text-center flex-grow-1">
      <h1>Dashboard</h1>
      <p>Signed in as {username}.</p>
      <Link className="btn btn-outline-primary" to="/logout">Log out</Link>
    </main>
  ) : (
    <main className="container py-5 text-center flex-grow-1">
      <h1>StorePilot</h1>
      <div className="d-flex justify-content-center gap-2">
        <Link className="btn btn-primary" to="/register">Register</Link>
        <Link className="btn btn-outline-primary" to="/login">Log in</Link>
      </div>
    </main>
  )
}

export default Dashboard
