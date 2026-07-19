import axios from 'axios'

export const isMockEnabled = __USE_MOCK__

export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 30_000,
  headers: {
    'Content-Type': 'application/json',
  },
})

http.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.error?.message || error.message || '请求失败，请稍后重试'
    return Promise.reject(new Error(message))
  },
)
