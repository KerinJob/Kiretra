import asyncio
import httpx
from sqlalchemy.exc import OperationalError
import main



async def get_health():
    transport = httpx.ASGITransport(app=main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1") as client:
        return await client.get("/api/health")


def test_catalogo_local():
    result = asyncio.run(get_health())
    assert result.status_code == 200
    assert result.headers["cache-control"] == "no-store"
    assert result.json() == {"status": "ok"}


def test_fallo_sin_filtrar_credenciales(monkeypatch):
    def offline():
        raise OperationalError("privado", {}, Exception("secreto"))

    monkeypatch.setattr(main.engine, "connect", offline)
    result = asyncio.run(get_health())
    assert result.status_code == 503
    assert result.json() == {"detail": "Base de datos no disponible"}


def test_local_start_and_vision_without_external_python_connections():
    """RNF01. Restricción del proceso hijo, sin cambiar la red del equipo."""
    from pathlib import Path
    import subprocess
    import sys

    subprocess.run([sys.executable, "-c", """
import sys
def local_only(event, args):
    if event in ("socket.connect", "socket.getaddrinfo"):
        host = args[1][0] if event == "socket.connect" else args[0]
        if host not in ("localhost", "127.0.0.1", "::1"):
            raise RuntimeError("Conexión externa durante la prueba local")
sys.addaudithook(local_only)
from main import health
from vision_diagnostic import diagnose
assert health() == {"status":"ok"}
assert diagnose()
"""], cwd=Path(__file__).resolve().parent, check=True, timeout=100)
