import axios from 'axios'
import Cookies from 'js-cookie'
import { isAccessTokenExpired, refreshTokens } from './auth'
import { BASE_URL } from './constants'

// For endpoints that need a login: renews the access token before sending
const useAxios = () => {
  const instance = axios.create({ baseURL: BASE_URL, timeout: 5000 })
  instance.interceptors.request.use(async (request) => {
    let access = Cookies.get('access_token')
    if (!access || isAccessTokenExpired(access)) {
      if (!Cookies.get('refresh_token')) return request
      access = (await refreshTokens()).access
    }
    request.headers.Authorization = `Bearer ${access}`
    return request
  })
  return instance
}

export default useAxios
