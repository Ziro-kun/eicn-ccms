import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const msg = err.response?.data?.detail || err.message || '알 수 없는 오류가 발생했습니다.'
    console.error('[API Error]', msg)
    return Promise.reject(new Error(msg))
  }
)

export default api
