"""Pruebas de integración: python -m unittest"""
import os
import tempfile
import unittest

os.environ["DATABASE"] = os.path.join(tempfile.mkdtemp(), "test.db")
from app import app  # noqa: E402


class FlujoReserva(unittest.TestCase):
    def test_flujo_completo(self):
        c = app.test_client()

        def registrar(email, rol):
            r = c.post("/api/auth/register", json={
                "nombre": "X", "email": email, "password": "petcare123", "rol": rol})
            self.assertEqual(r.status_code, 201)
            return {"Authorization": "Bearer " + r.get_json()["token"]}

        p, d = registrar("p@x.co", "proveedor"), registrar("d@x.co", "dueno")
        s = c.post("/api/servicios", headers=p, json={
            "titulo": "Paseo", "categoria": "paseo", "precio": 15000}).get_json()["id"]
        m = c.post("/api/mascotas", headers=d,
                   json={"nombre": "Luna", "especie": "Perro"}).get_json()["id"]
        reserva = {"servicio_id": s, "mascota_id": m, "fecha": "2027-01-10T10:00"}
        r = c.post("/api/reservas", headers=d, json=reserva)
        self.assertEqual(r.status_code, 201)
        rid = r.get_json()["id"]
        cruce = dict(reserva, fecha="2027-01-10T10:30")
        self.assertEqual(c.post("/api/reservas", headers=d, json=cruce).status_code, 409)
        url = f"/api/reservas/{rid}"
        self.assertEqual(c.patch(url + "/estado", headers=p,
                                 json={"estado": "finalizada"}).status_code, 409)
        self.assertEqual(c.patch(url + "/estado", headers=d,
                                 json={"estado": "confirmada"}).status_code, 403)
        for estado in ("confirmada", "en_curso", "finalizada"):
            self.assertEqual(c.patch(url + "/estado", headers=p,
                                     json={"estado": estado}).status_code, 200)
        self.assertEqual(c.post(url + "/calificacion", headers=d,
                                json={"calificacion": 5}).status_code, 200)
        self.assertEqual(c.get("/api/servicios").get_json()[0]["calificacion"], 5)
        self.assertEqual(c.get("/api/mascotas").status_code, 401)


if __name__ == "__main__":
    unittest.main()
