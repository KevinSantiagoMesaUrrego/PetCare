import { createContext, useContext, useEffect, useLayoutEffect, useState } from 'react'
import api from '../api/client.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [sesion, setSesion] = useState(() =>
    JSON.parse(localStorage.getItem('sesion') || 'null'))

  useEffect(() => {
    if (sesion) localStorage.setItem('sesion', JSON.stringify(sesion))
    else localStorage.removeItem('sesion')
  }, [sesion])

  useLayoutEffect(() => {
    const id = api.interceptors.response.use(undefined, (error) => {
      if (error.response?.status === 401) setSesion(null)
      return Promise.reject(error)
    })
    return () => api.interceptors.response.eject(id)
  }, [])

  const autenticar = async (ruta, datos) => {
    const { data } = await api.post(`/auth/${ruta}`, datos)
    localStorage.setItem('sesion', JSON.stringify(data))
    setSesion(data)
  }

  const valor = {
    usuario: sesion?.usuario ?? null,
    autenticar,
    salir: () => setSesion(null),
  }

  return <AuthContext.Provider value={valor}>{children}</AuthContext.Provider>
}

export const useAuth = () => useContext(AuthContext)
