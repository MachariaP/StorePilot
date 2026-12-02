import { BrowserRouter, Route, Routes } from 'react-router-dom'
import MainWrapper from './layouts/MainWrapper'
import Login from './views/auth/Login'
import Register from './views/auth/Register'

function App() {
  return (
    <BrowserRouter>
      <MainWrapper>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
        </Routes>
      </MainWrapper>
    </BrowserRouter>
  )
}

export default App
