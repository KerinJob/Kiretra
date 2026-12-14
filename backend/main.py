from pathlib import Path


from fastapi import Depends, FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware
from videos import router as videos_router
from evolution import router as evolution_router
from capture_api import router as capture_router
from sessions import router as sessions_router
from vision_api import router as vision_router
from angle_api import router as angle_router
from agenda import router as agenda_router
from patients import router as patients_router
from auth import engine, router, require_profile
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError



app = FastAPI(title="Kiretra", version="0.9.0", docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
app.include_router(router)
app.include_router(capture_router)
app.include_router(evolution_router)
app.include_router(videos_router)
app.include_router(patients_router)
app.include_router(agenda_router)
app.include_router(angle_router)
app.include_router(vision_router)
app.include_router(sessions_router)


@app.middleware("http")
async def local_only(request: Request, call_next):
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        origin = request.headers.get("origin")
        if (request.headers.get("x-kiretra") != "1"
                or (origin and origin != str(request.base_url).rstrip("/"))):
            return JSONResponse({"detail": "Solicitud no autorizada."}, status_code=403)
    result = await call_next(request)
    result.headers["X-Frame-Options"] = "DENY"
    result.headers["X-Content-Type-Options"] = "nosniff"
    if request.url.path.startswith("/api/"):
        result.headers["Cache-Control"] = "no-store"
    return result


@app.exception_handler(RequestValidationError)
async def invalid_input(request, exc):
    return JSONResponse({"detail": "Revisa los datos ingresados."}, status_code=422)


@app.exception_handler(SQLAlchemyError)
async def database_error(request, exc):
    return JSONResponse({"detail": "Base de datos no disponible"}, status_code=503)


@app.get("/api/health")
def health():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1 FROM movimiento LIMIT 1"))
    return {"status": "ok"}


class Movement(BaseModel):
    codigo: str
    nombre: str
    plano: str


@app.get("/api/movimientos", dependencies=[Depends(require_profile)])
def catalog() -> list[Movement]:
    with engine.connect() as conn:
        rows = conn.execute(text(
            "SELECT codigo, nombre, plano FROM movimiento ORDER BY codigo DESC"
        )).mappings().all()
    return [Movement(**row) for row in rows]


dist = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True), name="web")
