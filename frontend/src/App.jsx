import { BrowserRouter, Route, Routes } from 'react-router-dom'
import MainWrapper from './layouts/MainWrapper'
import CreatePassword from './views/auth/CreatePassword'
import ForgotPassword from './views/auth/ForgotPassword'
import Login from './views/auth/Login'
import Logout from './views/auth/Logout'
import Register from './views/auth/Register'
import Dashboard from './views/Dashboard'

function App() {
  return (
    <BrowserRouter>
      <MainWrapper>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/forgot-password" element={<ForgotPassword />} />
          <Route path="/create-new-password" element={<CreatePassword />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/logout" element={<Logout />} />
        </Routes>
      </MainWrapper>
    </BrowserRouter>
  )
}

export default App
