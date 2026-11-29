"""API REST de PetCare (Flask + SQLite + JWT)."""
import os
import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import Flask, g, jsonify, request, send_from_directory
from werkzeug.security import check_password_hash, generate_password_hash

BASE = os.path.dirname(os.path.abspath(__file__))
SECRET = os.environ.get("SECRET_KEY", "clave-solo-para-desarrollo-cambiar-en-produccion")
ORIGIN = os.environ.get("FRONTEND_ORIGIN", "http://localhost:5173")

# Máquina de estados de la reserva: estado actual -> estados permitidos
TRANSICIONES = {
    "pendiente": {"confirmada", "rechazada"},
    "confirmada": {"en_curso"},
    "en_curso": {"finalizada"},
}

app = Flask(__name__)
app.config["DATABASE"] = os.environ.get("DATABASE", os.path.join(BASE, "petcare.db"))


def db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def cerrar_db(_error):
    conexion = g.pop("db", None)
    if conexion:
        conexion.close()


def init_db():
    with app.app_context():
        with open(os.path.join(BASE, "schema.sql"), encoding="utf-8") as f:
            db().executescript(f.read())
        db().commit()


@app.after_request
def cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = ORIGIN
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE, OPTIONS"
    return resp


def error(mensaje, codigo):
    return jsonify(error=mensaje), codigo


def datos(*campos):
    """Devuelve el JSON recibido si trae todos los campos como texto o número."""
    cuerpo = request.get_json(silent=True)
    if not isinstance(cuerpo, dict):
        return None
    for campo in campos:
        valor = cuerpo.get(campo)
        if not isinstance(valor, (str, int, float)) or str(valor).strip() == "":
            return None
    return cuerpo


def requiere_rol(*roles):
    """Valida el token JWT y el rol del usuario."""
    def decorador(vista):
        @wraps(vista)
        def envoltura(*args, **kwargs):
            token = request.headers.get("Authorization", "").removeprefix("Bearer ")
            try:
                payload = jwt.decode(token, SECRET, algorithms=["HS256"])
            except jwt.PyJWTError:
                return error("Sesión no válida o expirada", 401)
            if roles and payload["rol"] not in roles:
                return error("Su rol no permite esta acción", 403)
            g.usuario_id, g.rol = int(payload["sub"]), payload["rol"]
            return vista(*args, **kwargs)
        return envoltura
    return decorador


def sesion(usuario):
    token = jwt.encode(
        {"sub": str(usuario["id"]), "rol": usuario["rol"],
         "exp": datetime.now(timezone.utc) + timedelta(hours=8)},
        SECRET, algorithm="HS256")
    return {"token": token, "usuario": {k: usuario[k] for k in ("id", "nombre", "email", "rol")}}


@app.post("/api/auth/register")
def registrar():
    d = datos("nombre", "email", "password", "rol")
    if not d or d["rol"] not in ("dueno", "proveedor") or len(str(d["password"])) < 8:
        return error("Datos inválidos (contraseña de mínimo 8 caracteres)", 400)
    try:
        cur = db().execute(
            "INSERT INTO usuarios (nombre, email, password, rol) VALUES (?, ?, ?, ?)",
            (str(d["nombre"]).strip(), str(d["email"]).strip().lower(),
             generate_password_hash(str(d["password"])), d["rol"]))
        db().commit()
    except sqlite3.IntegrityError:
        return error("El correo ya está registrado", 409)
    usuario = db().execute("SELECT * FROM usuarios WHERE id = ?", (cur.lastrowid,)).fetchone()
    return jsonify(sesion(usuario)), 201


@app.post("/api/auth/login")
def ingresar():
    d = datos("email", "password")
    if not d:
        return error("Correo y contraseña son obligatorios", 400)
    usuario = db().execute("SELECT * FROM usuarios WHERE email = ?",
                           (str(d["email"]).strip().lower(),)).fetchone()
    if not usuario or not check_password_hash(usuario["password"], str(d["password"])):
        return error("Credenciales incorrectas", 401)
    return jsonify(sesion(usuario))


@app.get("/api/mascotas")
@requiere_rol("dueno")
def listar_mascotas():
    filas = db().execute("SELECT * FROM mascotas WHERE dueno_id = ?", (g.usuario_id,))
    return jsonify([dict(f) for f in filas])


@app.post("/api/mascotas")
@requiere_rol("dueno")
def crear_mascota():
    d = datos("nombre", "especie")
    if not d:
        return error("Nombre y especie son obligatorios", 400)
    cur = db().execute("INSERT INTO mascotas (dueno_id, nombre, especie) VALUES (?, ?, ?)",
                       (g.usuario_id, str(d["nombre"]), str(d["especie"])))
    db().commit()
    return jsonify(id=cur.lastrowid, nombre=d["nombre"], especie=d["especie"]), 201


@app.get("/api/servicios")
def listar_servicios():
    categoria = request.args.get("categoria", "")
    texto = request.args.get("q", "")
    filas = db().execute(
        """SELECT s.*, u.nombre AS proveedor,
                  ROUND(AVG(r.calificacion), 1) AS calificacion
           FROM servicios s
           JOIN usuarios u ON u.id = s.proveedor_id
           LEFT JOIN reservas r ON r.servicio_id = s.id
           WHERE (? = '' OR s.categoria = ?) AND s.titulo LIKE ?
           GROUP BY s.id ORDER BY s.id""",
        (categoria, categoria, f"%{texto}%"))
    return jsonify([dict(f) for f in filas])


@app.post("/api/servicios")
@requiere_rol("proveedor")
def crear_servicio():
    d = datos("titulo", "categoria", "precio")
    try:
        precio = int(d["precio"])
    except (TypeError, ValueError, OverflowError):
        return error("Título, categoría y precio son obligatorios", 400)
    if precio <= 0 or precio > 100_000_000:
        return error("El precio no es válido", 400)
    cur = db().execute(
        "INSERT INTO servicios (proveedor_id, titulo, categoria, precio) VALUES (?, ?, ?, ?)",
        (g.usuario_id, str(d["titulo"]), str(d["categoria"]), precio))
    db().commit()
    return jsonify(id=cur.lastrowid), 201


@app.get("/api/reservas")
@requiere_rol("dueno", "proveedor")
def listar_reservas():
    columna = "m.dueno_id" if g.rol == "dueno" else "s.proveedor_id"
    filas = db().execute(
        f"""SELECT r.*, s.titulo AS servicio, m.nombre AS mascota
            FROM reservas r
            JOIN servicios s ON s.id = r.servicio_id
            JOIN mascotas m ON m.id = r.mascota_id
            WHERE {columna} = ? ORDER BY r.fecha""", (g.usuario_id,))
    return jsonify([dict(f) for f in filas])


@app.post("/api/reservas")
@requiere_rol("dueno")
def crear_reserva():
    d = datos("servicio_id", "mascota_id", "fecha")
    try:
        fecha = datetime.strptime(str(d["fecha"]), "%Y-%m-%dT%H:%M")
    except (TypeError, ValueError):
        return error("Servicio, mascota y fecha son obligatorios", 400)
    mascota = db().execute("SELECT id FROM mascotas WHERE id = ? AND dueno_id = ?",
                           (d["mascota_id"], g.usuario_id)).fetchone()
    servicio = db().execute("SELECT * FROM servicios WHERE id = ?",
                            (d["servicio_id"],)).fetchone()
    if not mascota or not servicio:
        return error("Mascota o servicio no encontrado", 404)
    # Cada reserva ocupa una hora: se impiden cruces en la agenda del proveedor
    ocupadas = db().execute(
        """SELECT r.fecha FROM reservas r JOIN servicios s ON s.id = r.servicio_id
           WHERE s.proveedor_id = ? AND r.estado != 'rechazada'""",
        (servicio["proveedor_id"],))
    if any(abs(datetime.fromisoformat(o["fecha"]) - fecha) < timedelta(hours=1) for o in ocupadas):
        return error("El proveedor ya tiene una reserva en ese horario", 409)
    cur = db().execute(
        "INSERT INTO reservas (servicio_id, mascota_id, fecha) VALUES (?, ?, ?)",
        (servicio["id"], mascota["id"], fecha.strftime("%Y-%m-%dT%H:%M")))
    db().commit()
    return jsonify(id=cur.lastrowid, estado="pendiente"), 201


def reserva_de(reserva_id):
    return db().execute(
        """SELECT r.*, s.proveedor_id, m.dueno_id FROM reservas r
           JOIN servicios s ON s.id = r.servicio_id
           JOIN mascotas m ON m.id = r.mascota_id WHERE r.id = ?""",
        (reserva_id,)).fetchone()


@app.patch("/api/reservas/<int:reserva_id>/estado")
@requiere_rol("proveedor")
def cambiar_estado(reserva_id):
    d = datos("estado")
    reserva = reserva_de(reserva_id)
    if not reserva or reserva["proveedor_id"] != g.usuario_id:
        return error("Reserva no encontrada", 404)
    if not d or d["estado"] not in TRANSICIONES.get(reserva["estado"], set()):
        return error("Cambio de estado no permitido", 409)
    db().execute("UPDATE reservas SET estado = ? WHERE id = ?", (d["estado"], reserva_id))
    db().commit()
    return jsonify(id=reserva_id, estado=d["estado"])


@app.post("/api/reservas/<int:reserva_id>/calificacion")
@requiere_rol("dueno")
def calificar(reserva_id):
    d = datos("calificacion")
    reserva = reserva_de(reserva_id)
    if not reserva or reserva["dueno_id"] != g.usuario_id:
        return error("Reserva no encontrada", 404)
    if not d or d["calificacion"] not in (1, 2, 3, 4, 5):
        return error("La calificación debe ser de 1 a 5", 400)
    if reserva["estado"] != "finalizada" or reserva["calificacion"]:
        return error("Solo se califica una vez una reserva finalizada", 409)
    db().execute("UPDATE reservas SET calificacion = ? WHERE id = ?",
                 (d["calificacion"], reserva_id))
    db().commit()
    return jsonify(id=reserva_id, calificacion=d["calificacion"])


@app.get("/api/openapi.json")
def openapi():
    return send_from_directory(BASE, "openapi.json")


@app.get("/api/docs")
def swagger_ui():
    return send_from_directory(BASE, "swagger.html")


init_db()

if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", 5000)))
