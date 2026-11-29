CREATE TABLE IF NOT EXISTS usuarios (
  id INTEGER PRIMARY KEY,
  nombre TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  password TEXT NOT NULL,
  rol TEXT NOT NULL CHECK (rol IN ('dueno', 'proveedor'))
);
CREATE TABLE IF NOT EXISTS mascotas (
  id INTEGER PRIMARY KEY,
  dueno_id INTEGER NOT NULL REFERENCES usuarios(id),
  nombre TEXT NOT NULL,
  especie TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS servicios (
  id INTEGER PRIMARY KEY,
  proveedor_id INTEGER NOT NULL REFERENCES usuarios(id),
  titulo TEXT NOT NULL,
  categoria TEXT NOT NULL,
  precio INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS reservas (
  id INTEGER PRIMARY KEY,
  servicio_id INTEGER NOT NULL REFERENCES servicios(id),
  mascota_id INTEGER NOT NULL REFERENCES mascotas(id),
  fecha TEXT NOT NULL,
  estado TEXT NOT NULL DEFAULT 'pendiente',
  calificacion INTEGER
);
