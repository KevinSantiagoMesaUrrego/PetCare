import { useEffect, useState } from 'react'
import api, { mensajeError } from '../api/client.js'

export default function Mascotas() {
  const [mascotas, setMascotas] = useState([])
  const [form, setForm] = useState({ nombre: '', especie: '' })
  const [error, setError] = useState('')

  useEffect(() => {
    api.get('/mascotas')
      .then(({ data }) => setMascotas(data))
      .catch((err) => setError(mensajeError(err)))
  }, [])

  const guardar = async (e) => {
    e.preventDefault()
    try {
      const { data } = await api.post('/mascotas', form)
      setMascotas((previas) => [...previas, data])
      setForm({ nombre: '', especie: '' })
      setError('')
    } catch (err) {
      setError(mensajeError(err))
    }
  }

  return (
    <>
      <h1>Mis mascotas</h1>
      <form className="fila" onSubmit={guardar}>
        <input placeholder="Nombre" value={form.nombre} required
               onChange={(e) => setForm({ ...form, nombre: e.target.value })} />
        <input placeholder="Especie" value={form.especie} required
               onChange={(e) => setForm({ ...form, especie: e.target.value })} />
        <button>Agregar</button>
      </form>
      {error && <p className="error">{error}</p>}
      <ul>{mascotas.map((m) => <li key={m.id}>{m.nombre} ({m.especie})</li>)}</ul>
    </>
  )
}
