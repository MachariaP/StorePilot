import axios from 'axios'
import { BASE_URL } from './constants'

let csrfPromise = null

export const getCookie = (name) => {
  const value = `; ${document.cookie}`
  const parts = value.split(`; ${name}=`)
  if (parts.length === 2) return decodeURIComponent(parts.pop().split(';').shift())
  return null
}

export const ensureCsrfToken = async () => {
  const existing = getCookie('csrftoken')
  if (existing) return existing

  csrfPromise ??= apiInstance.get('user/csrf/')
    .then(({ data }) => data.csrfToken || getCookie('csrftoken'))
    .finally(() => {
      csrfPromise = null
    })

  return csrfPromise
}

const apiInstance = axios.create({
  baseURL: BASE_URL,
  timeout: 10000,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
    Accept: 'application/json',
  },
})

apiInstance.interceptors.request.use(async (config) => {
  const method = (config.method || 'get').toLowerCase()

  if (!['get', 'head', 'options', 'trace'].includes(method)) {
    const csrfToken = await ensureCsrfToken()
    if (csrfToken) config.headers['X-CSRFToken'] = csrfToken
  }

  return config
})

export default apiInstance
