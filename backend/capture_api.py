"""Consentimiento y recepción efímera de una toma vinculada a una evaluación."""
import asyncio
from io import BytesIO
from threading import Event, Lock
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, StrictBool
from sqlalchemy import text
from starlette.concurrency import run_in_threadpool

from selection import prepare, read_ticket
from angles import Movement, Side
from auth import COOKIE, digest, engine, require_profile

router = APIRouter(prefix="/api/capturas", dependencies=[Depends(require_profile)])
slot = Lock()


class Consent(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    evaluacion_id: UUID
    version: int = Field(ge=1)
    movimiento: Movement
    lado: Side
    referencia: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._/-]{2,63}$")
    consentimiento: StrictBool
    supervision: StrictBool
    modalidad: Literal["resumen", "habitual", "piloto"] = "resumen"


@router.post("/autorizar", status_code=201)
def authorize(data: Consent, request: Request):
    if not data.consentimiento or not data.supervision:
        raise HTTPException(422, "Confirma el consentimiento documentado y la supervisión.")
    with engine.begin() as db:
        row = db.execute(text("""
            SELECT s.version, s.fin FROM evaluacion e JOIN sesion s ON s.id=e.sesion_id
            WHERE e.id=:id FOR SHARE OF s
        """), {"id": data.evaluacion_id}).mappings().first()
        if not row:
            raise HTTPException(404, "Evaluación inexistente.")
        if row["fin"] or row["version"] != data.version:
            raise HTTPException(409, "La sesión se cerró o cambió. Actualiza la ficha.")
        result = db.execute(text("""
            INSERT INTO autorizacion_captura
                (evaluacion_id, acceso_id, movimiento_id, lado, referencia, version_sesion, modalidad)
            SELECT :evaluacion_id, a.id, m.id, :lado, :referencia, :version, :modalidad
            FROM acceso a CROSS JOIN movimiento m
            WHERE a.token_hash=:token AND NOT a.revocado AND a.expira>now() AND m.codigo=:movimiento
            RETURNING id, expira
        """), {**data.model_dump(), "token": digest(request.cookies[COOKIE])}).mappings().first()
        if not result:
            raise HTTPException(409, "No se pudo autorizar la captura.")
        return result


def verify(uid, token):
    with engine.connect() as db:
        row = db.execute(text("""
            SELECT m.codigo, c.lado, c.modalidad FROM autorizacion_captura c
            JOIN movimiento m ON m.id=c.movimiento_id
            JOIN acceso a ON a.id=c.acceso_id
            JOIN fisioterapeuta f ON f.id=a.fisioterapeuta_id
            JOIN evaluacion e ON e.id=c.evaluacion_id
            JOIN sesion s ON s.id=e.sesion_id
            WHERE c.id=:uid AND a.token_hash=:token AND f.activo AND NOT a.revocado
              AND a.expira>now() AND c.expira>now() AND s.fin IS NULL AND s.version=c.version_sesion
        """), {"uid": uid, "token": token}).mappings().first()
        if not row:
            raise HTTPException(409, "La autorización ya no es válida. Vuelve a abrir la ficha.")
        return row


@router.post("/{uid}/analizar")
async def analyze(uid: UUID, request: Request, giro: Literal["0","90","180","270"]="0",
                  espejo: bool=False):
    token = digest(request.cookies[COOKIE])
    context = await run_in_threadpool(verify, uid, token)
    # El registro manual se realiza en la ficha externa del piloto antes de cada toma analizada.
    if context["modalidad"] == "piloto" and request.headers.get("x-referencia-anotada") != "1":
        raise HTTPException(409, "Anota la lectura del goniómetro antes de consultar el resultado.")
    mime = request.headers.get("content-type","").split(";")[0].strip().lower()
    if mime not in ("video/mp4", "video/webm"):
        raise HTTPException(415, "Formato no admitido. Usa MP4 o WebM.")
    if not slot.acquire(blocking=False):
        raise HTTPException(429, "Hay otra toma en proceso. Inténtalo en unos segundos.")
    cancel = Event()
    try:
        from clip import MAX_BYTES, InvalidClip, analyze_clip
        from pose import VisionError
        length = request.headers.get("content-length")
        if length and (not length.isdecimal() or int(length) > MAX_BYTES):
            raise HTTPException(413, "El video supera los 40 MiB.")
        with BytesIO() as data:
            async with asyncio.timeout(60):
                async for chunk in request.stream():
                    if data.tell() + len(chunk) > MAX_BYTES:
                        raise HTTPException(413, "El video supera los 40 MiB.")
                    data.write(chunk)
            if data.tell() == 0:
                raise HTTPException(422, "Archivo vacío.")
            data.seek(0)
            task = asyncio.create_task(run_in_threadpool(
                analyze_clip, data, mime, context["codigo"], context["lado"], int(giro), espejo, cancel,
                include_frames=context["modalidad"] != "resumen"))
            try:
                while not task.done():
                    await asyncio.wait([task], timeout=0.25)
                    if await request.is_disconnected():
                        cancel.set()
                result = await task
            except InvalidClip as exc:
                raise HTTPException(422, str(exc)) from None
            except (VisionError, RuntimeError, OSError):
                raise HTTPException(503, "Revisa el modelo local desde Estado del sistema.") from None
            finally:
                cancel.set()
            if "cuadros" in result:
                await run_in_threadpool(prepare, uid, result)
            await run_in_threadpool(verify, uid, token)
            return result
    except TimeoutError:
        raise HTTPException(408, "Se agotó el tiempo de recepción.") from None
    finally:
        slot.release()


class Confirmation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    comprobante: str = Field(min_length=1, max_length=128)


@router.post("/{uid}/confirmar")
def confirm(uid: UUID, body: Confirmation, request: Request):
    context = verify(uid, digest(request.cookies[COOKIE]))
    frame = read_ticket(uid, body.comprobante)
    if frame is None or context["modalidad"] == "resumen":
        raise HTTPException(409, "Lectura no verificable. Analiza de nuevo la toma.")
    return dict(**frame, movimiento=context["codigo"], lado=context["lado"], temporal=True)
