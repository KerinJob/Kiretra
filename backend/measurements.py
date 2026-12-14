"""Transacciones breves para intentos. Ningún video ni trayectoria se persiste."""
import json
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import text

from angles import ALGORITHM
from auth import engine
from selection import read_ticket


def guard(db, uid: UUID, token: str):
    row = db.execute(text("""
        SELECT m.codigo, c.lado, c.modalidad, c.repeticion, a.fisioterapeuta_id FROM autorizacion_captura c
        JOIN movimiento m ON m.id=c.movimiento_id
        JOIN acceso a ON a.id=c.acceso_id
        JOIN fisioterapeuta f ON f.id=a.fisioterapeuta_id
        JOIN evaluacion e ON e.id=c.evaluacion_id
        JOIN sesion s ON s.id=e.sesion_id
        WHERE c.id=:uid AND a.token_hash=:token AND f.activo AND NOT a.revocado
          AND a.expira>now() AND c.expira>now() AND s.fin IS NULL AND s.version=c.version_sesion FOR SHARE OF s, a, f
    """), {"uid": uid, "token": token}).mappings().first()
    if not row:
        raise HTTPException(409, "La autorización ya no es válida. Vuelve a abrir la ficha.")
    return row



def verify(uid: UUID, token: str):
    with engine.begin() as db:
        return guard(db, uid, token)


def begin(uid: UUID, token: str, mime: str, turn: int, mirror: bool, reason: str | None,
          video_id: UUID | None = None, content: bytes | None = None):
    from pose import SHA
    with engine.begin() as db:
        guard(db, uid, token)
        if video_id and not db.scalar(text("""
            SELECT 1 FROM autorizacion_captura c JOIN evaluacion e ON e.id=c.evaluacion_id
            JOIN sesion s ON s.id=e.sesion_id JOIN video_paciente v ON v.paciente_id=s.paciente_id
            JOIN archivo_video b ON b.video_id=v.id WHERE c.id=:uid AND v.id=:vid
            AND v.movimiento_id=c.movimiento_id AND v.lado=c.lado AND v.eliminado_en IS NULL
            AND b.contenido=:content FOR SHARE OF v
        """),dict(uid=uid,vid=video_id,content=content)):
            raise HTTPException(409,"El video no corresponde al paciente, movimiento o lado.")
        # Serializa la numeración incluso para autorizaciones distintas.
        mid = db.scalar(text("""
            INSERT INTO medicion(evaluacion_id,movimiento_id,lado,repeticion)
            SELECT evaluacion_id,movimiento_id,lado,repeticion FROM autorizacion_captura WHERE id=:uid
            ON CONFLICT(evaluacion_id,movimiento_id,lado,repeticion)
            DO UPDATE SET repeticion=excluded.repeticion RETURNING id
        """), {"uid":uid})
        previous = db.execute(text("""
            SELECT numero,estado,id FROM intento WHERE medicion_id=:mid
            ORDER BY numero DESC LIMIT 1 FOR UPDATE
        """), {"mid":mid}).mappings().first()
        if previous:
            if previous["estado"] == "confirmado":
                raise HTTPException(409, "Esta repetición ya tiene una medición. Elige otra repetición.")
            if not reason:
                raise HTTPException(409, "Indica el motivo para volver a analizar esta repetición.")
            db.execute(text("""
                UPDATE intento SET estado=CASE WHEN estado='pendiente' THEN 'fallido' ELSE 'descartado' END,
                    incidencias=CASE WHEN estado='pendiente' THEN '{"interrumpido": 1}' ELSE incidencias END
                WHERE id=:id AND estado IN ('pendiente','revisable')
            """), {"id":previous["id"]})
        return db.execute(text("""
            INSERT INTO intento(medicion_id, autorizacion_id, numero, motivo, estado,
                                modelo, algoritmo, protocolo, formato, giro, espejo, video_id)
            VALUES (:mid,:uid,:number,:reason,'pendiente',:model,:algorithm,'6.6',:mime,:turn,:mirror,:vid)
            RETURNING id,numero
        """), dict(mid=mid,uid=uid,number=previous["numero"]+1 if previous else 1,
                   reason=reason if previous else None, model=SHA, algorithm=ALGORITHM,
                   mime=mime,turn=turn,mirror=mirror,vid=video_id)).mappings().one()


def fail(attempt: UUID, issue: str):
    with engine.begin() as db:
        db.execute(text("""
            UPDATE intento SET estado='fallido', incidencias=CAST(:issues AS jsonb)
            WHERE id=:id AND estado='pendiente'
        """), dict(id=attempt,issues=json.dumps({issue:1})))


def finish(uid: UUID, token: str, attempt: UUID, report: dict):
    with engine.begin() as db:
        guard(db, uid, token)
        issues = report["incidencias"]
        if not report["validos"] and not issues:
            issues = {"sin_lectura":1}
        updated = db.scalar(text("""
            UPDATE intento SET estado=:status, incidencias=CAST(:issues AS jsonb),
                duracion_ms=:duracion_ms, fotogramas=:fotogramas, validos=:validos
            WHERE id=:id AND autorizacion_id=:uid AND estado='pendiente' RETURNING id
        """), dict(id=attempt,uid=uid,issues=json.dumps(issues),
                   status="revisable" if report["validos"] else "fallido",
                   duracion_ms=report["duracion_ms"],fotogramas=report["fotogramas"],validos=report["validos"]))
        if not updated:
            raise HTTPException(409, "Se inició otro intento. Actualiza la ficha.")


def save(uid: UUID, token: str, attempt: UUID, ticket: str):
    with engine.begin() as db:
        context = guard(db, uid, token)
        frame = read_ticket(attempt, ticket)
        if not frame or context["modalidad"] == "resumen":
            raise HTTPException(409, "Lectura no verificable. Analiza de nuevo la toma.")
        saved = db.scalar(text("""
            UPDATE intento SET estado='confirmado', cuadro=:cuadro, tiempo_ms=:tiempo_ms,
                angulo=:angulo, confirmado_por_id=:author, confirmado_en=clock_timestamp()
            WHERE id=:id AND autorizacion_id=:uid AND estado='revisable' RETURNING numero
        """), dict(**frame,author=context["fisioterapeuta_id"],uid=uid,id=attempt))
        if not saved:
            raise HTTPException(409, "El intento ya no admite cambios. Consulta la evaluación.")
        return dict(**frame, movimiento=context["codigo"], lado=context["lado"],
                    repeticion=context["repeticion"], numero=saved, intento_id=attempt)
