import Cookies from 'js-cookie'
import { jwtDecode } from 'jwt-decode'
import { useAuthStore } from '../store/auth'
import apiInstance from './axios'
import { forgetCart } from './cartId'

const COOKIE = { secure: true, sameSite: 'strict' }

const errorFrom = (error) => error.response?.data?.detail ?? error.response?.data ?? 'Something went wrong'

export const setAuthUser = (access, refresh) => {
  Cookies.set('access_token', access, { ...COOKIE, expires: 1 })
  Cookies.set('refresh_token', refresh, { ...COOKIE, expires: 7 })
  useAuthStore.getState().setUser(jwtDecode(access))
  useAuthStore.getState().setLoading(false)
}

export const logout = () => {
  const refresh = Cookies.get('refresh_token')
  // Ends the session on the server too; this device is signed out whether or not that succeeds
  if (refresh) {
    apiInstance.post('user/logout/', { refresh })
      .catch((error) => console.warn('Could not end the session on the server', error))
  }
  Cookies.remove('access_token')
  Cookies.remove('refresh_token')
  forgetCart() // the next person on this device starts with an empty cart
  useAuthStore.getState().setUser(null)
}

export const login = async (email, password) => {
  try {
    const { data } = await apiInstance.post('user/token/', { email, password })
    setAuthUser(data.access, data.refresh)
    return { data, error: null }
  } catch (error) {
    return { data: null, error: errorFrom(error) }
  }
}

export const register = async (fullName, email, phone, password, password2) => {
  try {
    const { data } = await apiInstance.post('user/register/', {
      full_name: fullName, email, phone, password, password2,
    })
    const { error } = await login(email, password)
    return { data, error }
  } catch (error) {
    return { data: null, error: errorFrom(error) }
  }
}

export const isAccessTokenExpired = (token) => {
  try {
    return jwtDecode(token).exp < Date.now() / 1000
  } catch {
    return true
  }
}

let pendingRefresh = null

// Refresh tokens work only once, so simultaneous callers must share one request
export const refreshTokens = () => {
  pendingRefresh ??= apiInstance
    .post('user/token/refresh/', { refresh: Cookies.get('refresh_token') })
    .then(({ data }) => {
      setAuthUser(data.access, data.refresh)
      return data
    })
    .catch((error) => {
      if (error.response?.status === 401) logout()
      throw error
    })
    .finally(() => {
      pendingRefresh = null
    })
  return pendingRefresh
}

// Restores the session from cookies when the app loads
export const setUser = async () => {
  const access = Cookies.get('access_token')
  const refresh = Cookies.get('refresh_token')
  if (!refresh) return
  if (!access || isAccessTokenExpired(access)) await refreshTokens()
  else setAuthUser(access, refresh)
}

export const requestPasswordReset = async (email) => {
  try {
    const { data } = await apiInstance.post('user/password-reset/', { email })
    return { data, error: null }
  } catch (error) {
    return { data: null, error: errorFrom(error) }
  }
}

export const changePassword = async (uidb64, token, password) => {
  try {
    const { data } = await apiInstance.post('user/password-change/', { uidb64, token, password })
    logout() // the server has revoked every session
    return { data, error: null }
  } catch (error) {
    return { data: null, error: errorFrom(error) }
  }
}
