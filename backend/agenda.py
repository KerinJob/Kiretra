"""Agenda local. Las fechas de entrada y salida corresponden a Tarija."""
from datetime import date, datetime, time, timedelta
from typing import Literal
from uuid import UUID
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from auth import engine, require_profile

TZ = ZoneInfo("America/La_Paz")
router = APIRouter(prefix="/api/agenda", dependencies=[Depends(require_profile)])


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Slot(Input):
    programado_id: UUID
    fecha: date
    inicio: time
    fin: time
    motivo: str | None = Field(None, max_length=250)

    def values(self):
        if self.inicio.tzinfo or self.fin.tzinfo or self.fin <= self.inicio:
            raise HTTPException(422, "La hora final debe ser posterior al inicio en el mismo día.")
        return dict(staff=self.programado_id, start=datetime.combine(self.fecha, self.inicio, TZ),
                    end=datetime.combine(self.fecha, self.fin, TZ), reason=self.motivo or None)


class Booking(Slot):
    paciente_id: UUID


class Move(Slot):
    version: int = Field(ge=1)


class Outcome(Input):
    version: int = Field(ge=1)
    estado: Literal["cancelada", "inasistencia"]


class Start(Input):
    paciente_id: UUID
    atendio_id: UUID
    cita_id: UUID | None = None
    version: int | None = Field(None, ge=1)
    motivo_sustitucion: str | None = Field(None, max_length=250)

    @model_validator(mode="after")
    def linked(self):
        if (self.cita_id is None) != (self.version is None):
            raise ValueError("La versión corresponde a la cita")
        return self


def active(db, patient, staff):
    owner = db.scalar(text("SELECT responsable_id FROM paciente WHERE id=:p AND activo FOR SHARE"),
                      {"p": patient})
    if not owner:
        raise HTTPException(422, "Selecciona un paciente activo.")
    if not db.scalar(text("SELECT activo FROM fisioterapeuta WHERE id=:f FOR SHARE"), {"f": staff}):
        raise HTTPException(422, "Selecciona un profesional activo.")
    return owner


def pending(db, uid, version):
    row = db.execute(text("SELECT * FROM cita WHERE id=:id FOR UPDATE"), {"id": uid}).mappings().first()
    if not row:
        raise HTTPException(404, "Cita inexistente.")
    if row["estado"] != "programada" or row["version"] != version:
        raise HTTPException(409, "La cita cambió. Actualiza la agenda antes de continuar.")
    return row


def execute(db, sql, params):
    try:
        return db.execute(text(sql), params).mappings().one()
    except IntegrityError as exc:
        messages = {
            "turno_profesional": "El fisioterapeuta tiene otra cita en ese horario.",
            "turno_paciente": "El paciente tiene otra cita en ese horario.",
            "abierta_atendio_id": "El profesional ya tiene una sesión abierta.",
            "abierta_paciente_id": "El paciente ya tiene una sesión abierta.",
        }
        reason = messages.get(exc.orig.diag.constraint_name)
        if reason:
            raise HTTPException(409, reason) from None
        raise


@router.get("")
def agenda(desde: date, dias: int = Query(1, ge=1, le=7), profesional: UUID | None = None):
    start = datetime.combine(desde, time.min, TZ)
    filters = "" if not profesional else " AND (c.programado_id=:staff OR s.atendio_id=:staff)"
    with engine.connect() as db:
        rows = db.execute(text("""
            SELECT c.id AS cita_id, c.version, c.programado_id, f.nombre AS programado,
                c.motivo, s.id AS sesion_id, s.version AS version_sesion, s.atendio_id, a.nombre AS atendio,
                s.motivo_sustitucion, s.inicio AS apertura, s.fin AS cierre,
                coalesce(c.inicio,s.inicio) AS inicio, coalesce(c.fin,s.fin) AS fin,
                coalesce(c.estado, CASE WHEN s.fin IS NULL THEN 'en_atencion' ELSE 'completada' END) AS estado,
                p.id AS paciente_id, p.nombres || ' ' || p.apellidos AS paciente, p.codigo,
                coalesce(s.responsable_id,p.responsable_id) AS responsable_id, r.nombre AS responsable
            FROM cita c FULL JOIN sesion s ON s.cita_id=c.id
            JOIN paciente p ON p.id=coalesce(c.paciente_id,s.paciente_id)
            JOIN fisioterapeuta r ON r.id=coalesce(s.responsable_id,p.responsable_id)
            LEFT JOIN fisioterapeuta f ON f.id=c.programado_id
            LEFT JOIN fisioterapeuta a ON a.id=s.atendio_id
            WHERE ((coalesce(c.inicio,s.inicio)>=:start AND coalesce(c.inicio,s.inicio)<:end)
                OR (s.id IS NOT NULL AND s.fin IS NULL AND coalesce(c.inicio,s.inicio)<:start
                    AND :start<=now() AND now()<:end))
        """ + filters + " ORDER BY inicio, p.codigo"), {
            "start": start, "end": start + timedelta(days=dias), "staff": profesional,
        }).mappings().all()
    return [{key: value.astimezone(TZ) if isinstance(value, datetime) else value
             for key, value in row.items()} for row in rows]


@router.post("/citas", status_code=201)
def book(data: Booking):
    with engine.begin() as db:
        active(db, data.paciente_id, data.programado_id)
        return execute(db, """
            INSERT INTO cita(paciente_id,programado_id,inicio,fin,motivo)
            VALUES (:patient,:staff,:start,:end,:reason) RETURNING id, version
        """, {**data.values(), "patient": data.paciente_id})


@router.put("/citas/{uid}")
def reschedule(uid: UUID, data: Move):
    with engine.begin() as db:
        row = pending(db, uid, data.version)
        active(db, row["paciente_id"], data.programado_id)
        return execute(db, """
            UPDATE cita SET inicio=:start, fin=:end, programado_id=:staff,
                motivo=:reason, version=version+1 WHERE id=:id RETURNING id, version
        """, {**data.values(), "id": uid})


@router.patch("/citas/{uid}")
def outcome(uid: UUID, data: Outcome):
    with engine.begin() as db:
        row = pending(db, uid, data.version)
        if data.estado == "inasistencia" and row["inicio"] > datetime.now(TZ):
            raise HTTPException(422, "Espera al inicio de la cita para marcar la inasistencia.")
        return execute(db, """
            UPDATE cita SET estado=:state, version=version+1 WHERE id=:id RETURNING id, estado
        """, {"state": data.estado, "id": uid})


@router.post("/sesiones", status_code=201)
def start_session(data: Start):
    with engine.begin() as db:
        appointment = pending(db, data.cita_id, data.version) if data.cita_id else None
        owner = active(db, data.paciente_id, data.atendio_id)
        if appointment:
            if appointment["paciente_id"] != data.paciente_id:
                raise HTTPException(409, "La cita pertenece a otro paciente.")
            if appointment["inicio"].astimezone(TZ).date() != datetime.now(TZ).date():
                raise HTTPException(422, "Reprograma la cita para hoy antes de atender.")
            db.execute(text("UPDATE cita SET estado='en_atencion', version=version+1 WHERE id=:id"),
                       {"id": data.cita_id})
        expected = appointment["programado_id"] if appointment else owner
        if expected != data.atendio_id and not data.motivo_sustitucion:
            raise HTTPException(422, "Indica el motivo de la sustitución.")
        return execute(db, """
            INSERT INTO sesion (paciente_id,cita_id,responsable_id,atendio_id,motivo_sustitucion)
            VALUES (:paciente_id,:cita_id,:owner,:atendio_id,:motivo_sustitucion)
            RETURNING id, cita_id, responsable_id, atendio_id
        """, {**data.model_dump(), "owner": owner})


class Close(Input):
    version: int | None = Field(None, ge=1)


@router.post("/sesiones/{uid}/cerrar")
def finish(uid: UUID, data: Close | None = None):
    with engine.begin() as db:
        # Las llamadas previas a la fase 5 solo pueden cerrar una ficha sin notas.
        expected = data.version if data and data.version else 1
        current = db.scalar(text("SELECT version FROM sesion WHERE id=:id FOR UPDATE"), {"id": uid})
        if current != expected:
            raise HTTPException(409, "La ficha cambió. Actualízala antes de finalizar.")
        row = db.execute(text("""
            UPDATE sesion SET fin=clock_timestamp() WHERE id=:id AND fin IS NULL
            RETURNING id,cita_id
        """), {"id": uid}).mappings().first()
        if not row:
            raise HTTPException(409, "Sesión inexistente o ya cerrada.")
        if row["cita_id"]:
            db.execute(text("UPDATE cita SET estado='completada', version=version+1 WHERE id=:id"),
                       {"id": row["cita_id"]})
        return row
