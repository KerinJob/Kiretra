import asyncio
import secrets
from uuid import uuid4

import pytest
from sqlalchemy import text

from accounts import update_account
from auth import engine
from test_auth import client

BASE = "/api/pacientes"


@pytest.fixture
def team():
    members = []
    with engine.begin() as conn:
        for label in ("Luz", "Luis"):
            username = "test_" + secrets.token_hex(10)
            password = secrets.token_urlsafe(24)
            uid = update_account(conn, "crear", username, label, password)
            members.append((str(uid), {"usuario": username, "clave": password}))
    try:
        yield members
    finally:
        with engine.begin() as conn:
            for uid, _ in members:
                conn.execute(text("DELETE FROM paciente WHERE responsable_id=:uid"), {"uid": uid})
                conn.execute(text("DELETE FROM fisioterapeuta WHERE id=:uid"), {"uid": uid})


def test_f02(team):
    (a, auth_a), (b, auth_b) = team
    suffix = secrets.token_hex(7)

    async def check():
        async with client() as first, client() as other:
            assert (await first.post(BASE + "/buscar", json={})).status_code == 401
            assert (await first.post("/api/login", json=auth_a)).status_code == 200
            assert (await other.post("/api/login", json=auth_b)).status_code == 200
            data = dict(nombres="María", apellidos="Ríos " + suffix,
                        documento="AB- " + suffix, responsable_id=a, nacimiento="2001-02-03", antecedentes="Dato de prueba")
            response = await first.post(BASE, json=data)
            assert response.status_code == 201, response.text
            row = response.json()
            url = BASE + "/" + row["id"]
            assert (await other.get(url)).json() == row
            for term in (row["codigo"], "maria rios " + suffix, "ab" + suffix):
                found = await other.post(BASE + "/buscar", json={"texto": term, "responsable_id": a})
                assert found.json()["total"] == 1
                summary = found.json()["items"][0]
                assert summary["id"] == row["id"]
                assert {"antecedentes", "nacimiento", "telefono"}.isdisjoint(summary)
            collision = await other.post(BASE, json={**data, "nombres": "Otra", "documento": "ab" + suffix})
            assert collision.status_code == 409 and "documento" in collision.json()["detail"]
            edit = {**data, "version": 1, "responsable_id": b, "telefono": "+591 70000000"}
            result = await other.put(url, json=edit)
            assert result.json()["responsable_id"] == b
            assert (await first.put(url, json=edit)).status_code == 409
            for version, active in [(2, False), (3, True)]:
                result = await first.patch(url + "/estado", json={"version": version, "activo": active})
                assert result.json()["activo"] is active
                records = (await other.post(BASE + "/buscar", json={"texto": suffix, "activo": active})).json()
                assert records["items"][0]["codigo"] == row["codigo"]
                detail = (await other.get(url)).json()
                assert detail["telefono"] == edit["telefono"]
                assert detail["antecedentes"] == data["antecedentes"]
                if not active:
                    assert (await other.post(BASE, json={**edit, "version": 3})).status_code == 422
                    assert (await other.post(BASE, json={**data, "nombres": "Nueva"})).status_code == 409

    asyncio.run(check())


def test_optional_and_validation(team):
    (uid, login), (_, other) = team

    async def check():
        async with client() as c:
            await c.post("/api/login", json=login)
            data = dict(nombres="Eva", apellidos="Prueba " + secrets.token_hex(6), responsable_id=uid)
            for invalid in [{"nombres": " "}, {"telefono": "hola"}, {"documento": "..."},
                            {"responsable_id": str(uuid4())}, {"nacimiento": "2999-01-01"}]:
                assert (await c.post(BASE, json={**data, **invalid})).status_code == 422
            assert (await c.post(BASE, json=data)).status_code == 201
            warning = await c.post(BASE, json=data)
            assert warning.status_code == 409 and warning.json()["detail"]["tipo"] == "homonimo"
            assert (await c.post(BASE, json={**data, "confirmar_homonimo": True})).status_code == 201
            with engine.begin() as conn:
                update_account(conn, "desactivar", other["usuario"])
            users = (await c.get(BASE + "/responsables")).json()
            assert other["usuario"] not in {u["usuario"] for u in users}
            assert (await c.post(BASE, json={**data, "responsable_id": team[1][0]})).status_code == 422

    asyncio.run(check())
