import axios from 'axios'

export const client = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:5000/api/v1',
})

client.interceptors.request.use((config) => {
  const token = localStorage.getItem('sms_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

client.interceptors.response.use((response) => response, (error) => {
  if (error.response?.status === 401 && !error.config?.url?.includes('/auth/login')) {
    localStorage.removeItem('sms_token')
    window.dispatchEvent(new Event('sms-session-expired'))
  }
  return Promise.reject(error)
})
