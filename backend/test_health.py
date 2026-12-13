import asyncio
import httpx
from sqlalchemy.exc import OperationalError
import main



async def get_health():
    transport = httpx.ASGITransport(app=main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        return await client.get("/api/health")


def test_catalogo_local():
    result = asyncio.run(get_health())
    assert result.status_code == 200
    assert result.headers["cache-control"] == "no-store"
    assert result.json() == {"status": "ok", "movimientos": [
        {"codigo": "flexion_codo", "nombre": "Flexión de codo", "plano": "Sagital"},
        {"codigo": "abduccion_hombro", "nombre": "Abducción de hombro", "plano": "Frontal"},
    ]}


def test_fallo_sin_filtrar_credenciales(monkeypatch):
    def offline():
        raise OperationalError("privado", {}, Exception("secreto"))

    monkeypatch.setattr(main.engine, "connect", offline)
    result = asyncio.run(get_health())
    assert result.status_code == 503
    assert result.json() == {"detail": "Base de datos no disponible"}
