import { useEffect, useReducer } from 'react'
import api, { mensajeError } from '../api/client.js'
import { useAuth } from '../context/AuthContext.jsx'

const inicial = { lista: [], cargando: true, error: '' }

function reducer(estado, accion) {
  switch (accion.type) {
    case 'cargadas':
      return { lista: accion.lista, cargando: false, error: '' }
    case 'actualizada':
      return {
        ...estado,
        error: '',
        lista: estado.lista.map((r) =>
          r.id === accion.id ? { ...r, ...accion.cambios } : r),
      }
    case 'error':
      return { ...estado, cargando: false, error: accion.mensaje }
    default:
      return estado
  }
}

const siguientes = {
  pendiente: ['confirmada', 'rechazada'],
  confirmada: ['en_curso'],
  en_curso: ['finalizada'],
}

export default function Reservas() {
  const { usuario } = useAuth()
  const [estado, dispatch] = useReducer(reducer, inicial)
  const fallo = (err) => dispatch({ type: 'error', mensaje: mensajeError(err) })

  useEffect(() => {
    api.get('/reservas')
      .then(({ data }) => dispatch({ type: 'cargadas', lista: data }))
      .catch(fallo)
  }, [])

  const cambiarEstado = (id, nuevo) =>
    api.patch(`/reservas/${id}/estado`, { estado: nuevo })
      .then(() => dispatch({ type: 'actualizada', id, cambios: { estado: nuevo } }))
      .catch(fallo)

  const calificar = (id, calificacion) =>
    api.post(`/reservas/${id}/calificacion`, { calificacion })
      .then(() => dispatch({ type: 'actualizada', id, cambios: { calificacion } }))
      .catch(fallo)

  if (estado.cargando) return <p>Cargando…</p>

  return (
    <>
      <h1>Reservas</h1>
      {estado.error && <p className="error">{estado.error}</p>}
      {estado.lista.length === 0 && <p>Todavía no hay reservas.</p>}
      {estado.lista.map((r) => (
        <article className="tarjeta" key={r.id}>
          <h2>{r.servicio} — {r.mascota}</h2>
          <p>{r.fecha.replace('T', ' ')} · <span className="estado">{r.estado.replace('_', ' ')}</span></p>
          {usuario.rol === 'proveedor' && (siguientes[r.estado] || []).map((s) => (
            <button key={s} onClick={() => cambiarEstado(r.id, s)}>
              Marcar {s.replace('_', ' ')}
            </button>
          ))}
          {usuario.rol === 'dueno' && r.estado === 'finalizada' && !r.calificacion && (
            <div className="fila">Calificar:
              {[1, 2, 3, 4, 5].map((n) => (
                <button key={n} onClick={() => calificar(r.id, n)}>{n}★</button>
              ))}
            </div>
          )}
          {r.calificacion && <p>Calificación: {r.calificacion} ★</p>}
        </article>
      ))}
    </>
  )
}
