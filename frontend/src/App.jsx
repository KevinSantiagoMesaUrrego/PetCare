import { Navigate, NavLink, Route, Routes } from 'react-router-dom'
import RutaPrivada from './components/RutaPrivada.jsx'
import { useAuth } from './context/AuthContext.jsx'
import Acceso from './pages/Acceso.jsx'
import Catalogo from './pages/Catalogo.jsx'
import Mascotas from './pages/Mascotas.jsx'
import Reservas from './pages/Reservas.jsx'

export default function App() {
  const { usuario, salir } = useAuth()

  return (
    <>
      <header>
        <strong>PetCare</strong>
        <nav>
          <NavLink to="/">Servicios</NavLink>
          {usuario?.rol === 'dueno' && <NavLink to="/mascotas">Mis mascotas</NavLink>}
          {usuario && <NavLink to="/reservas">Reservas</NavLink>}
          {usuario
            ? <button onClick={salir}>Salir ({usuario.nombre})</button>
            : <NavLink to="/acceso">Ingresar</NavLink>}
        </nav>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Catalogo />} />
          <Route path="/acceso" element={<Acceso />} />
          <Route path="/mascotas" element={<RutaPrivada rol="dueno"><Mascotas /></RutaPrivada>} />
          <Route path="/reservas" element={<RutaPrivada><Reservas /></RutaPrivada>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </>
  )
}
