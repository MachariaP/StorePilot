import axios from 'axios'
import { BASE_URL } from './constants'

// For public endpoints; use useAxios() for ones that need a login
const apiInstance = axios.create({
  baseURL: BASE_URL,
  timeout: 5000,
  headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
})

export default apiInstance
