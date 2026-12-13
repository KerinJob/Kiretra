"""Evolución de lecturas confirmadas, ordenada por inicio de atención."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import text

from auth import engine, require_profile

router = APIRouter(prefix="/api/pacientes", dependencies=[Depends(require_profile)])

READINGS = """
    SELECT m.id, m.lado, m.repeticion, v.codigo AS movimiento, v.nombre,
           s.id AS sesion_id, s.inicio, e.id AS evaluacion_id, e.motivo,
           i.angulo, i.numero AS intento, c.modalidad
    FROM sesion s
    JOIN evaluacion e ON e.sesion_id=s.id
    JOIN medicion m ON m.evaluacion_id=e.id
    JOIN movimiento v ON v.id=m.movimiento_id
    JOIN intento i ON i.medicion_id=m.id AND i.estado='confirmado'
    JOIN autorizacion_captura c ON c.id=i.autorizacion_id
    WHERE s.paciente_id=:patient
"""
ORDER = " ORDER BY s.inicio, s.id, e.fecha, e.id, m.repeticion"


class Pair(BaseModel):
    model_config = ConfigDict(extra="forbid")
    primera: UUID
    segunda: UUID


@router.get("/{patient}/evolucion")
def evolution(patient: UUID):
    with engine.connect() as db:
        if not db.scalar(text("SELECT 1 FROM paciente WHERE id=:patient"), {"patient":patient}):
            raise HTTPException(404, "Paciente inexistente.")
        return db.execute(text(READINGS + ORDER), {"patient":patient}).mappings().all()


@router.post("/{patient}/comparar")
def compare(patient: UUID, pair: Pair):
    with engine.connect() as db:
        rows = db.execute(text(READINGS + " AND m.id IN (:primera,:segunda)" + ORDER),
                          {"patient":patient, **pair.model_dump()}).mappings().all()
    if len(rows) != 2:
        raise HTTPException(422, "Elige dos mediciones confirmadas del paciente.")
    first, last = rows
    if first["sesion_id"] == last["sesion_id"] or first["inicio"] == last["inicio"]:
        raise HTTPException(422, "Elige sesiones con distintos momentos de inicio.")
    if first["movimiento"] != last["movimiento"] or first["lado"] != last["lado"]:
        raise HTTPException(422, "Las mediciones deben corresponder al mismo movimiento y lado.")
    return {"anterior":first, "posterior":last, "diferencia":last["angulo"]-first["angulo"]}
