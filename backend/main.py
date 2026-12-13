from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from database import make_engine

app = FastAPI(title="Kiretra", version="0.1.0")
engine = make_engine()


class Movement(BaseModel):
    codigo: str
    nombre: str
    plano: str


class Health(BaseModel):
    status: Literal["ok"]
    movimientos: list[Movement]


@app.get("/api/health")
def health(response: Response) -> Health:
    response.headers["Cache-Control"] = "no-store"
    try:
        with engine.connect() as conn:
            rows = conn.execute(text(
                "SELECT codigo, nombre, plano FROM movimiento ORDER BY codigo DESC"
            )).mappings().all()
    except SQLAlchemyError:
        raise HTTPException(503, "Base de datos no disponible",
                            headers={"Cache-Control": "no-store"}) from None
    return Health(status="ok", movimientos=[Movement(**row) for row in rows])


dist = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True), name="web")
