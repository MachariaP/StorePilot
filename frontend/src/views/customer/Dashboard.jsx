import { useAuthStore } from '../../store/auth'

// A starting point; orders and settings arrive with the customer dashboard lectures
const Dashboard = () => {
  const username = useAuthStore((state) => state.user().username)

  return (
    <main className="container py-4 flex-grow-1">
      <h1 className="h3">Dashboard</h1>
      <p>Signed in as {username}.</p>
    </main>
  )
}

export default Dashboard
