# PetCare

Aplicación web para reservar servicios de mascotas. Back-end: Flask, SQLite, JWT y Swagger. Front-end: React, React Router y Axios.

## Ejecutar el back-end
```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python seed.py                   # datos de demostración
python app.py                    # http://localhost:5000/api/docs
python -m unittest               # pruebas
```

## Ejecutar el front-end (otra terminal, Node 18 o superior)
```bash
cd frontend
npm install
npm run dev                      # http://localhost:5173
```

Usuarios de demostración (contraseña `petcare123`): `camila@petcare.test` (dueña) y `carlos@petcare.test` (proveedor).

## Despliegue
1. **API (Render):** crear un Blueprint desde el repositorio (usa `render.yaml`) y definir `FRONTEND_ORIGIN` con la URL del front-end, sin barra final.
2. **Front-end (Vercel):** importar el repositorio con Root Directory `frontend` y la variable `VITE_API_URL=https://<su-api>/api`.

El plan gratuito de Render borra los archivos locales (incluida la base SQLite) al reiniciar o suspenderse.
