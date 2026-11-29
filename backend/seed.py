from app import app, db

with app.app_context():
    if db().execute("SELECT 1 FROM usuarios LIMIT 1").fetchone():
        raise SystemExit("La base de datos ya tiene datos.")

cliente = app.test_client()


def registrar(nombre, email, rol):
    r = cliente.post("/api/auth/register", json={
        "nombre": nombre, "email": email, "password": "petcare123", "rol": rol})
    return {"Authorization": f"Bearer {r.get_json()['token']}"}


proveedor = registrar("Carlos", "carlos@petcare.test", "proveedor")
dueno = registrar("Camila", "camila@petcare.test", "dueno")
for titulo, categoria, precio in [("Paseo de una hora", "paseo", 15000),
                                  ("Baño y peluquería", "peluqueria", 45000),
                                  ("Guardería por día", "guarderia", 35000)]:
    cliente.post("/api/servicios", headers=proveedor,
                 json={"titulo": titulo, "categoria": categoria, "precio": precio})
cliente.post("/api/mascotas", headers=dueno, json={"nombre": "Luna", "especie": "Perro"})
print("Datos de demostración cargados.")
