import { Link } from 'react-router-dom'
import { useAuthStore } from '../store/auth'

// Temporary landing page until the shop pages exist
const Dashboard = () => {
  const loggedIn = useAuthStore((state) => state.isLoggedIn())
  const username = useAuthStore((state) => state.user().username)

  return loggedIn ? (
    <main>
      <h1>Dashboard</h1>
      <p>Signed in as {username}.</p>
      <Link to="/logout">Log out</Link>
    </main>
  ) : (
    <main>
      <h1>StorePilot</h1>
      <nav>
        <Link to="/register">Register</Link>
        <Link to="/login">Log in</Link>
      </nav>
    </main>
  )
}

export default Dashboard
