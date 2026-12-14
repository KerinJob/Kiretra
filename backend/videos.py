"""Biblioteca privada de videos con autorización de conservación."""
import asyncio
from io import BytesIO
import re
from threading import Event, Lock
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import text
from starlette.concurrency import run_in_threadpool

from angles import Movement, Side
from auth import COOKIE, digest, engine, require_profile

router = APIRouter(prefix="/api/pacientes/{patient}/videos", dependencies=[Depends(require_profile)])
slot = Lock()


def silent_copy(data, mime, movement, side):
    import av
    from clip import analyze_clip, container_type, InvalidClip, MAX_BYTES
    try:
        fmt, codecs = container_type(data, mime)
        with av.open(data, format=fmt, options={"protocol_whitelist":"pipe"}) as source:
            if len(source.streams.video)!=1 or source.streams.video[0].codec_context.name not in codecs:
                raise InvalidClip("Usa MP4 con H.264 o WebM con VP8 o VP9.")
            stream = source.streams.video[0]
            output = BytesIO()
            with av.open(output, mode="w", format=mime.split("/")[1]) as dest:
                track = dest.add_stream_from_template(stream)
                track.metadata.clear()
                for packet in source.demux(stream):
                    if not packet.size:
                        continue
                    packet.stream = track
                    dest.mux(packet)
        if output.tell()>MAX_BYTES or len(output.getbuffer())>MAX_BYTES:
            raise InvalidClip("El video supera los 40 MiB.")
        output.seek(0)
        info = analyze_clip(output,mime,movement,side,0,False,Event(),inspect_only=True)
        return output.getvalue(),info["duracion_ms"]
    except InvalidClip as exc:
        raise HTTPException(422,str(exc)) from None
    except (av.FFmpegError, ValueError, OverflowError, OSError):
        raise HTTPException(422,"No se pudo leer el video. Revisa el archivo y su formato.") from None


def store(patient, token, movement, side, ref, mime, raw, ms):
    with engine.begin() as db:
        vid = db.scalar(text("""
            INSERT INTO video_paciente(paciente_id,autor_id,referencia,movimiento_id,lado,formato,duracion_ms)
            SELECT p.id,f.id,:ref,m.id,:side,:mime,:ms FROM paciente p CROSS JOIN movimiento m
            CROSS JOIN acceso a JOIN fisioterapeuta f ON f.id=a.fisioterapeuta_id
            WHERE p.id=:p AND p.activo AND m.codigo=:code AND f.activo
                AND NOT a.revocado AND a.expira>now() AND a.token_hash=:token
            FOR SHARE OF p,a,f RETURNING id
        """), dict(p=patient,token=token,ref=ref,code=movement,side=side,mime=mime,ms=ms))
        if not vid:
            raise HTTPException(409,"Revisa la ficha del paciente y tu sesión.")
        db.execute(text("INSERT INTO archivo_video VALUES (:id,:data)"),dict(id=vid,data=raw))
        return {"id":vid}


@router.post("",status_code=201)
async def upload(patient: UUID, movimiento: Movement, lado: Side, request: Request):
    ref = request.headers.get("x-referencia","")
    if request.headers.get("x-conservar")!="1" or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{2,63}",ref):
        raise HTTPException(422,"Confirma el consentimiento para conservar el video y su referencia.")
    mime = request.headers.get("content-type","").split(";")[0].lower()
    if mime not in ("video/mp4","video/webm"):
        raise HTTPException(415,"Selecciona un video MP4 o WebM.")
    if not slot.acquire(False):
        raise HTTPException(429,"Hay otro video en proceso. Inténtalo en unos segundos.")
    try:
        from clip import MAX_BYTES
        with BytesIO() as data:
            async with asyncio.timeout(60):
                async for chunk in request.stream():
                    if data.tell()+len(chunk)>MAX_BYTES:
                        raise HTTPException(413,"El video supera los 40 MiB.")
                    data.write(chunk)
            data.seek(0)
            raw,ms = await run_in_threadpool(silent_copy,data,mime,movimiento,lado)
            return await run_in_threadpool(store,patient,digest(request.cookies[COOKIE]),
                                           movimiento,lado,ref,mime,raw,ms)
    except TimeoutError:
        raise HTTPException(408,"Se agotó el tiempo de carga.") from None
    finally:
        slot.release()


@router.get("")
def library(patient: UUID):
    with engine.connect() as db:
        return db.execute(text("""
            SELECT v.id,v.creado_en,v.lado,v.referencia,v.duracion_ms,m.nombre,m.codigo AS movimiento,
                   f.nombre AS autor, r.angulo, r.sesion_id
            FROM video_paciente v JOIN archivo_video a ON a.video_id=v.id
            JOIN movimiento m ON m.id=v.movimiento_id JOIN fisioterapeuta f ON f.id=v.autor_id
            LEFT JOIN LATERAL (
                SELECT i.angulo,e.sesion_id FROM intento i JOIN medicion med ON med.id=i.medicion_id
                JOIN evaluacion e ON e.id=med.evaluacion_id
                WHERE i.video_id=v.id AND i.estado='confirmado' ORDER BY i.confirmado_en DESC LIMIT 1
            ) r ON true
            WHERE v.paciente_id=:p AND v.eliminado_en IS NULL ORDER BY v.creado_en DESC
        """),dict(p=patient)).mappings().all()


@router.get("/{vid}")
def play(patient: UUID, vid: UUID):
    with engine.connect() as db:
        row = db.execute(text("""
            SELECT v.formato,a.contenido FROM video_paciente v JOIN archivo_video a ON a.video_id=v.id
            WHERE v.id=:id AND v.paciente_id=:p AND v.eliminado_en IS NULL
        """),dict(p=patient,id=vid)).first()
    if not row:
        raise HTTPException(404,"El video ya no está disponible.")
    return Response(bytes(row.contenido),media_type=row.formato,
                    headers={"X-Content-Type-Options":"nosniff","Cross-Origin-Resource-Policy":"same-origin"})


@router.delete("/{vid}")
def remove(patient: UUID, vid: UUID, request: Request):
    with engine.begin() as db:
        changed = db.scalar(text("""
            UPDATE video_paciente v SET eliminado_en=now(),eliminado_por_id=a.fisioterapeuta_id
            FROM acceso a WHERE a.token_hash=:token AND NOT a.revocado AND a.expira>now()
            AND v.id=:vid AND v.paciente_id=:p AND v.eliminado_en IS NULL RETURNING v.id
        """),dict(p=patient,vid=vid,token=digest(request.cookies[COOKIE])))
        if not changed:
            raise HTTPException(404,"Video no disponible.")
        db.execute(text("DELETE FROM archivo_video WHERE video_id=:vid"),dict(vid=vid))
    return {"eliminado":True}
