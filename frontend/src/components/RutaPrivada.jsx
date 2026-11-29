import { Navigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'

export default function RutaPrivada({ rol, children }) {
  const { usuario } = useAuth()
  if (!usuario) return <Navigate to="/acceso" replace />
  if (rol && usuario.rol !== rol) return <Navigate to="/" replace />
  return children
}
