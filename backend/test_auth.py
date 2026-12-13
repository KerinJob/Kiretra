import asyncio
import secrets

import httpx
import pytest
from sqlalchemy import text

from accounts import update_account
from auth import COOKIE, digest, engine
from main import app


@pytest.fixture
def account():
    user = "test_" + secrets.token_hex(8)
    password = secrets.token_urlsafe(24)
    with engine.begin() as conn:
        uid = update_account(conn, "crear", user, "Fisio Prueba", password)
    try:
        yield uid, {"usuario": user, "clave": password}
    finally:
        with engine.begin() as conn:
            conn.execute(text("DELETE FROM fisioterapeuta WHERE id=:uid"), {"uid": uid})


def client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                             base_url="http://127.0.0.1", headers={"X-Kiretra": "1"})


def test_f01(account):
    uid, data = account

    async def check():
        async with client() as c:
            assert (await c.get("/api/movimientos")).status_code == 401
            bad = await c.post("/api/login", json={**data, "clave": "incorrecta"})
            assert bad.status_code == 401
            result = await c.post("/api/login", json=data)
            assert result.status_code == 200
            assert "httponly" in result.headers["set-cookie"].lower()
            assert "samesite=strict" in result.headers["set-cookie"].lower()
            token = c.cookies[COOKIE]
            with engine.connect() as conn:
                assert conn.scalar(text("SELECT password_hash FROM fisioterapeuta WHERE id=:id"),
                                   {"id": uid}).startswith("$argon2id$")
                assert conn.scalar(text("SELECT token_hash FROM acceso WHERE fisioterapeuta_id=:id"),
                                   {"id": uid}) == digest(token)
            assert (await c.get("/api/me")).json() == {"usuario": data["usuario"], "nombre": "Fisio Prueba"}
            assert [m["codigo"] for m in (await c.get("/api/movimientos")).json()] == [
                "flexion_codo", "abduccion_hombro"]
            assert (await c.post("/api/logout")).status_code == 204
            assert COOKIE not in c.cookies
            c.cookies.set(COOKIE, token)
            assert (await c.get("/api/me")).status_code == 401

    asyncio.run(check())


def test_expiry_and_deactivation(account):
    uid, data = account

    async def check():
        async with client() as c:
            assert (await c.post("/api/login", json=data)).status_code == 200
            with engine.begin() as conn:
                conn.execute(text("UPDATE acceso SET expira=now() WHERE fisioterapeuta_id=:id"), {"id": uid})
            assert (await c.get("/api/me")).status_code == 401
            assert (await c.post("/api/login", json=data)).status_code == 200
            with engine.begin() as conn:
                update_account(conn, "desactivar", data["usuario"])
            assert (await c.get("/api/movimientos")).status_code == 401
            assert (await c.post("/api/login", json=data)).status_code == 401
            with engine.begin() as conn:
                update_account(conn, "activar", data["usuario"])
            assert (await c.get("/api/me")).status_code == 401
            assert (await c.post("/api/login", json=data)).status_code == 200
            with engine.begin() as conn:
                update_account(conn, "clave", data["usuario"], password=secrets.token_urlsafe())
            assert (await c.get("/api/me")).status_code == 401
            assert (await c.post("/api/login", json=data)).status_code == 401

    asyncio.run(check())


def test_origin_and_validation():
    async def check():
        async with client() as c:
            assert (await c.post("/api/logout", headers={"origin": "https://example.org"})).status_code == 403
            value = secrets.token_hex(80)
            res = await c.post("/api/login", json={"usuario": "demo", "clave": value})
            assert res.status_code == 422 and value not in res.text
            del c.headers["X-Kiretra"]
            assert (await c.post("/api/logout")).status_code == 403

    asyncio.run(check())
