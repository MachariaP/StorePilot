import { Navigate } from 'react-router-dom'
import { useAuthStore } from '../store/auth'

const PrivateRoute = ({ children }) => {
  // Call isLoggedIn: the function itself is always truthy and would let everyone in
  const loggedIn = useAuthStore((state) => state.isLoggedIn())
  return loggedIn ? children : <Navigate to="/login" replace />
}

export default PrivateRoute
