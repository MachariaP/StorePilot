import apiInstance from './axios'
import { logout, refreshTokens } from './auth'

let responseInterceptorAdded = false

const useAxios = () => {
  if (!responseInterceptorAdded) {
    apiInstance.interceptors.response.use(
      (response) => response,
      async (error) => {
        const originalRequest = error.config

        if (
          error.response?.status === 401
          && originalRequest
          && !originalRequest._retry
          && !originalRequest.url?.includes('user/token/')
          && !originalRequest.url?.includes('user/logout/')
        ) {
          originalRequest._retry = true

          try {
            await refreshTokens()
            return apiInstance(originalRequest)
          } catch {
            await logout()
          }
        }

        return Promise.reject(error)
      },
    )

    responseInterceptorAdded = true
  }

  return apiInstance
}

export default useAxios
