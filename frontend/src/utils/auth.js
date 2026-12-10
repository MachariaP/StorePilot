import { useAuthStore } from '../store/auth'
import apiInstance, { ensureCsrfToken } from './axios'
import { forgetCart } from './cartId'

const errorFrom = (error) => error.response?.data?.detail ?? error.response?.data ?? 'Something went wrong'

let pendingRefresh = null

const setSessionUser = (user) => {
  useAuthStore.getState().setUser(user)
  useAuthStore.getState().setLoading(false)
}

const clearSessionUser = () => {
  useAuthStore.getState().setUser(null)
  useAuthStore.getState().setLoading(false)
}

export const logout = async () => {
  try {
    await apiInstance.post('user/logout/')
  } catch (error) {
    console.warn('Could not end the session on the server', error)
  } finally {
    forgetCart()
    clearSessionUser()
  }
}

export const login = async (email, password, rememberMe = false) => {
  try {
    await ensureCsrfToken()

    const { data } = await apiInstance.post('user/token/', {
      email,
      password,
      remember_me: rememberMe,
    })

    setSessionUser(data.user)

    return { data, error: null }
  } catch (error) {
    clearSessionUser()
    return { data: null, error: errorFrom(error) }
  }
}

export const register = async (fullName, email, phone, password, password2) => {
  try {
    const { data } = await apiInstance.post('user/register/', {
      full_name: fullName,
      email,
      phone,
      password,
      password2,
    })

    const { error } = await login(email, password)

    return { data, error }
  } catch (error) {
    return { data: null, error: errorFrom(error) }
  }
}

export const refreshTokens = () => {
  pendingRefresh ??= apiInstance
    .post('user/token/refresh/')
    .then(({ data }) => {
      setSessionUser(data.user)
      return data
    })
    .catch((error) => {
      if (error.response?.status === 401) clearSessionUser()
      throw error
    })
    .finally(() => {
      pendingRefresh = null
    })

  return pendingRefresh
}

export const setUser = async () => {
  useAuthStore.getState().setLoading(true)

  try {
    const { data } = await apiInstance.get('user/session/')
    setSessionUser(data.user)
  } catch (error) {
    if (error.response?.status === 401) {
      try {
        await refreshTokens()
      } catch {
        clearSessionUser()
      }
    } else {
      clearSessionUser()
    }
  }
}

// After the server has set new cookies (shop registration, password change on the same device),
// reload the session from the server instead of trusting data sent back in the response body.
export const setAuthUser = async () => {
  await setUser()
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
    const { data } = await apiInstance.post('user/password-change/', {
      uidb64,
      token,
      password,
    })

    clearSessionUser()

    return { data, error: null }
  } catch (error) {
    return { data: null, error: errorFrom(error) }
  }
}
