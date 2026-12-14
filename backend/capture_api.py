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

from selection import prepare
from measurements import begin, fail, finish, guard, save, verify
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
    repeticion: int = Field(default=1, ge=1, le=2147483647, strict=True)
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
                (evaluacion_id, acceso_id, movimiento_id, lado, referencia, version_sesion, modalidad, repeticion)
            SELECT :evaluacion_id, a.id, m.id, :lado, :referencia, :version, :modalidad, :repeticion
            FROM acceso a CROSS JOIN movimiento m
            WHERE a.token_hash=:token AND NOT a.revocado AND a.expira>now() AND m.codigo=:movimiento
            RETURNING id, expira
        """), {**data.model_dump(), "token": digest(request.cookies[COOKIE])}).mappings().first()
        if not result:
            raise HTTPException(409, "No se pudo autorizar la captura.")
        return result


@router.post("/{uid}/analizar")
async def analyze(uid: UUID, request: Request, giro: Literal["0","90","180","270"]="0",
                  espejo: bool=False, video_id: UUID | None=None,
                  motivo: Literal["encuadre","orientacion","movimiento","seguimiento","tecnico","revision"] | None=None):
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
    attempt = None
    issue = "interrumpido"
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
            if context["modalidad"] != "resumen":
                attempt = await run_in_threadpool(begin, uid, token, mime, int(giro), espejo, motivo,
                                                  video_id, data.getvalue() if video_id else None)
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
                issue = "video_invalido" if not cancel.is_set() else "interrumpido"
                raise HTTPException(422, str(exc)) from None
            except (VisionError, RuntimeError, OSError):
                issue = "error_modelo"
                raise HTTPException(503, "No se pudo procesar la toma. Vuelve a intentarlo o solicita ayuda.") from None
            finally:
                cancel.set()
            if attempt:
                if await request.is_disconnected():
                    raise HTTPException(408, "Análisis interrumpido.")
                await run_in_threadpool(prepare, attempt["id"], result)
                await run_in_threadpool(finish, uid, token, attempt["id"], result)
                result.update(intento_id=attempt["id"], numero=attempt["numero"], repeticion=context["repeticion"])
                attempt = None
            else:
                await run_in_threadpool(verify, uid, token)
            return result
    except TimeoutError:
        raise HTTPException(408, "Se agotó el tiempo de recepción.") from None
    finally:
        slot.release()
        if attempt:
            await asyncio.shield(run_in_threadpool(fail, attempt["id"], issue))


class Attempt(BaseModel):
    model_config = ConfigDict(extra="forbid")
    intento_id: UUID


class Confirmation(Attempt):
    comprobante: str = Field(min_length=1, max_length=128)


@router.post("/{uid}/descartar")
def discard(uid: UUID, body: Attempt, request: Request):
    with engine.begin() as db:
        guard(db, uid, digest(request.cookies[COOKIE]))
        changed = db.scalar(text("""
            UPDATE intento SET estado='descartado'
            WHERE id=:id AND autorizacion_id=:uid AND estado='revisable'
            RETURNING id
        """), {"uid":uid, "id":body.intento_id})
        if not changed:
            raise HTTPException(409, "Este intento ya no está disponible. Actualiza la ficha.")
        return {"estado":"descartado"}


@router.post("/{uid}/confirmar")
def confirm(uid: UUID, body: Confirmation, request: Request):
    return save(uid, digest(request.cookies[COOKIE]), body.intento_id, body.comprobante)
