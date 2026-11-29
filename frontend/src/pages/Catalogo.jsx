import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api, { mensajeError } from '../api/client.js'
import { useAuth } from '../context/AuthContext.jsx'

const categorias = ['paseo', 'peluqueria', 'veterinaria', 'guarderia']

export default function Catalogo() {
  const { usuario } = useAuth()
  const navigate = useNavigate()
  const [servicios, setServicios] = useState([])
  const [mascotas, setMascotas] = useState([])
  const [filtro, setFiltro] = useState({ categoria: '', q: '' })
  const [reserva, setReserva] = useState({ mascota_id: '', fecha: '' })
  const [nuevo, setNuevo] = useState({ titulo: '', categoria: 'paseo', precio: '' })
  const [version, setVersion] = useState(0)
  const [aviso, setAviso] = useState('')


  useEffect(() => {
    let vigente = true
    api.get('/servicios', { params: filtro })
      .then(({ data }) => vigente && setServicios(data))
      .catch((err) => vigente && setAviso(mensajeError(err)))
    return () => { vigente = false }
  }, [filtro, version])

  useEffect(() => {
    if (usuario?.rol !== 'dueno') return
    api.get('/mascotas')
      .then(({ data }) => setMascotas(data))
      .catch((err) => setAviso(mensajeError(err)))
  }, [usuario])

  const reservar = async (servicio_id) => {
    if (!reserva.mascota_id || !reserva.fecha) return setAviso('Elija mascota y fecha')
    try {
      await api.post('/reservas', {
        servicio_id, mascota_id: Number(reserva.mascota_id), fecha: reserva.fecha,
      })
      navigate('/reservas')
    } catch (err) {
      setAviso(mensajeError(err))
    }
  }

  const publicar = async (e) => {
    e.preventDefault()
    try {
      await api.post('/servicios', nuevo)
      setNuevo({ titulo: '', categoria: 'paseo', precio: '' })
      setVersion((v) => v + 1)
      setAviso('Servicio publicado')
    } catch (err) {
      setAviso(mensajeError(err))
    }
  }

  return (
    <>
      <h1>Servicios para mascotas</h1>
      <div className="fila">
        <input placeholder="Buscar" value={filtro.q}
               onChange={(e) => setFiltro({ ...filtro, q: e.target.value })} />
        <select value={filtro.categoria}
                onChange={(e) => setFiltro({ ...filtro, categoria: e.target.value })}>
          <option value="">Todas las categorías</option>
          {categorias.map((c) => <option key={c}>{c}</option>)}
        </select>
      </div>

      {usuario?.rol === 'dueno' && (
        <div className="fila">
          <select value={reserva.mascota_id}
                  onChange={(e) => setReserva({ ...reserva, mascota_id: e.target.value })}>
            <option value="">Elija su mascota</option>
            {mascotas.map((m) => <option key={m.id} value={m.id}>{m.nombre}</option>)}
          </select>
          <input type="datetime-local" value={reserva.fecha}
                 onChange={(e) => setReserva({ ...reserva, fecha: e.target.value })} />
        </div>
      )}

      {usuario?.rol === 'proveedor' && (
        <form className="fila" onSubmit={publicar}>
          <input placeholder="Nuevo servicio" value={nuevo.titulo} required
                 onChange={(e) => setNuevo({ ...nuevo, titulo: e.target.value })} />
          <select value={nuevo.categoria}
                  onChange={(e) => setNuevo({ ...nuevo, categoria: e.target.value })}>
            {categorias.map((c) => <option key={c}>{c}</option>)}
          </select>
          <input type="number" min="1" placeholder="Precio" value={nuevo.precio} required
                 onChange={(e) => setNuevo({ ...nuevo, precio: e.target.value })} />
          <button>Publicar</button>
        </form>
      )}

      {aviso && <p className="aviso">{aviso}</p>}

      <div className="rejilla">
        {servicios.map((s) => (
          <article className="tarjeta" key={s.id}>
            <h2>{s.titulo}</h2>
            <p>{s.categoria} · {s.proveedor}</p>
            <p><strong>${s.precio.toLocaleString('es-CO')}</strong>
              {' · '}{s.calificacion ? `★ ${s.calificacion}` : 'Sin calificaciones'}</p>
            {usuario?.rol === 'dueno' && <button onClick={() => reservar(s.id)}>Reservar</button>}
          </article>
        ))}
      </div>
    </>
  )
}
