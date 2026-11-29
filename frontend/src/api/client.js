import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:5000/api',
  timeout: 60000,
})


api.interceptors.request.use((config) => {
  const sesion = JSON.parse(localStorage.getItem('sesion') || 'null')
  if (sesion) config.headers.Authorization = `Bearer ${sesion.token}`
  return config
})

export const mensajeError = (error) =>
  error.response?.data?.error || 'No fue posible conectar con el servidor'

export default api
