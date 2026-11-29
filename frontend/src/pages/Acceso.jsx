import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { mensajeError } from '../api/client.js'
import { useAuth } from '../context/AuthContext.jsx'

const inicial = { nombre: '', email: '', password: '', rol: 'dueno' }

export default function Acceso() {
  const { autenticar } = useAuth()
  const navigate = useNavigate()
  const [registro, setRegistro] = useState(false)
  const [form, setForm] = useState(inicial)
  const [error, setError] = useState('')

  const cambiar = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const enviar = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await autenticar(registro ? 'register' : 'login', form)
      navigate('/')
    } catch (err) {
      setError(mensajeError(err))
    }
  }

  return (
    <form className="tarjeta" onSubmit={enviar}>
      <h1>{registro ? 'Crear cuenta' : 'Iniciar sesión'}</h1>
      {registro && (
        <>
          <input name="nombre" placeholder="Nombre" value={form.nombre} onChange={cambiar} required />
          <select name="rol" value={form.rol} onChange={cambiar}>
            <option value="dueno">Dueño de mascota</option>
            <option value="proveedor">Proveedor de servicios</option>
          </select>
        </>
      )}
      <input name="email" type="email" placeholder="Correo" value={form.email} onChange={cambiar} required />
      <input name="password" type="password" placeholder="Contraseña" value={form.password}
             onChange={cambiar} minLength={8} required />
      {error && <p className="error">{error}</p>}
      <button>{registro ? 'Registrarme' : 'Entrar'}</button>
      <button type="button" className="enlace" onClick={() => setRegistro(!registro)}>
        {registro ? 'Ya tengo cuenta' : 'Quiero registrarme'}
      </button>
    </form>
  )
}
