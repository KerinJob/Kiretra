"""Historial compartido y documentación de una atención abierta."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import text

from auth import Profile, engine, require_profile
from patients import fold

router = APIRouter(prefix="/api/sesiones", dependencies=[Depends(require_profile)])

SUMMARY = """
    SELECT s.id, s.paciente_id, s.cita_id, s.inicio, s.fin, p.codigo,
           p.nombres || ' ' || p.apellidos AS paciente, f.nombre AS atendio,
           (SELECT count(*) FROM evaluacion e WHERE e.sesion_id=s.id) AS cantidad
"""
SOURCE = """
    FROM sesion s JOIN paciente p ON p.id=s.paciente_id
    JOIN fisioterapeuta f ON f.id=s.atendio_id
"""


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Search(Input):
    paciente_id: UUID | None = None
    texto: str = Field(default="", max_length=180)
    abierta: bool | None = None
    pagina: int = Field(default=1, ge=1, le=1000000)


class Note(Input):
    version: int = Field(ge=1)
    observaciones: str | None = Field(None, max_length=4000)


class Evaluation(Note):
    motivo: str = Field(min_length=1, max_length=500)
    antecedentes: str | None = Field(None, max_length=2000)
    diagnostico_profesional: str | None = Field(None, max_length=2000)

    @field_validator("motivo")
    @classmethod
    def nonempty(cls, value):
        if not value.strip():
            raise ValueError("Falta el motivo")
        return value


@router.post("/buscar")
def search(data: Search):
    predicates = []
    params = {"offset": (data.pagina-1)*10}
    if data.paciente_id:
        predicates.append("s.paciente_id=:patient")
        params["patient"] = data.paciente_id
    if data.texto:
        predicates.append("(strpos(p.nombre_busqueda,:name)>0 OR strpos(p.codigo,:code)>0)")
        params.update(name=fold(" ".join(data.texto.split())), code=data.texto.upper())
    if data.abierta is not None:
        predicates.append("s.fin IS NULL" if data.abierta else "s.fin IS NOT NULL")
    where = " WHERE " + " AND ".join(predicates) if predicates else ""
    with engine.connect() as db:
        total = db.scalar(text("SELECT count(*) " + SOURCE + where), params)
        items = db.execute(text(SUMMARY + SOURCE + where + """
            ORDER BY (s.fin IS NULL) DESC, s.inicio DESC, s.id LIMIT 10 OFFSET :offset
        """), params).mappings().all()
    return {"total": total, "items": items}


def read(db, uid):
    session = db.execute(text(SUMMARY + """,
        s.version, s.observaciones, s.anotado_en, n.nombre AS anotado_por,
        s.motivo_sustitucion, r.nombre AS responsable, g.nombre AS programado,
        c.motivo AS motivo_cita, p.antecedentes AS antecedentes_generales
    """ + SOURCE + """
        JOIN fisioterapeuta r ON r.id=s.responsable_id
        LEFT JOIN cita c ON c.id=s.cita_id
        LEFT JOIN fisioterapeuta g ON g.id=c.programado_id
        LEFT JOIN fisioterapeuta n ON n.id=s.anotado_por_id
        WHERE s.id=:id FOR SHARE OF s
    """), {"id": uid}).mappings().first()
    if not session:
        raise HTTPException(404, "Sesión inexistente.")
    evaluations = db.execute(text("""
        SELECT e.id, e.fecha, e.motivo, e.antecedentes, e.diagnostico_profesional,
               e.observaciones, e.actualizado_en, a.nombre AS autor, b.nombre AS editor
        FROM evaluacion e
        JOIN fisioterapeuta a ON a.id=e.creado_por_id
        JOIN fisioterapeuta b ON b.id=e.actualizado_por_id
        WHERE e.sesion_id=:id ORDER BY e.fecha DESC, e.id
    """), {"id": uid}).mappings().all()
    attempts = db.execute(text("""
        SELECT m.evaluacion_id, m.id AS medicion_id, m.repeticion, m.lado, v.nombre,
               v.codigo AS movimiento, v.articulacion, i.id, i.numero, i.creado_en,
               i.estado, i.incidencias, i.motivo, i.angulo, i.cuadro, i.tiempo_ms,
               i.confirmado_en, f.nombre AS confirmado_por, c.modalidad,
               i.fotogramas, i.validos, i.algoritmo, i.modelo, i.protocolo,
               i.giro, i.espejo, i.formato, i.duracion_ms, autor.nombre AS analizado_por
        FROM evaluacion e JOIN medicion m ON m.evaluacion_id=e.id
        JOIN movimiento v ON v.id=m.movimiento_id JOIN intento i ON i.medicion_id=m.id
        JOIN autorizacion_captura c ON c.id=i.autorizacion_id
        JOIN acceso a ON a.id=c.acceso_id JOIN fisioterapeuta autor ON autor.id=a.fisioterapeuta_id
        LEFT JOIN fisioterapeuta f ON f.id=i.confirmado_por_id
        WHERE e.sesion_id=:id ORDER BY v.nombre,m.lado,m.repeticion,i.numero
    """), {"id": uid}).mappings()
    by_eval = {e["id"]: [] for e in evaluations}
    for attempt in attempts:
        by_eval[attempt["evaluacion_id"]].append(attempt)
    return {**session, "evaluaciones": [{**e, "intentos": by_eval[e["id"]]} for e in evaluations]}


@router.get("/{uid}")
def detail(uid: UUID):
    with engine.connect() as db:
        return read(db, uid)


def begin_edit(db, uid: UUID, version: int, profile: Profile):
    row = db.execute(text("SELECT fin, version FROM sesion WHERE id=:id FOR UPDATE"),
                     {"id": uid}).mappings().first()
    if not row:
        raise HTTPException(404, "Sesión inexistente.")
    if row["fin"]:
        raise HTTPException(409, "Esta sesión ya está cerrada.")
    if row["version"] != version:
        raise HTTPException(409, "La ficha cambió. Revisa tus notas y vuelve a abrirla antes de guardar.")
    db.execute(text("UPDATE sesion SET version=version+1 WHERE id=:id"), {"id": uid})
    return db.scalar(text("SELECT id FROM fisioterapeuta WHERE usuario=:user AND activo"),
                     {"user": profile.usuario})


@router.patch("/{uid}")
def notes(uid: UUID, data: Note, profile: Profile = Depends(require_profile)):
    with engine.begin() as db:
        author = begin_edit(db, uid, data.version, profile)
        db.execute(text("""
            UPDATE sesion SET observaciones=:note, anotado_en=now(), anotado_por_id=:author
            WHERE id=:id
        """), {"id": uid, "note": data.observaciones or None, "author": author})
        return read(db, uid)


def save(uid: UUID, data: Evaluation, profile: Profile, eid: UUID | None = None):
    with engine.begin() as db:
        author = begin_edit(db, uid, data.version, profile)
        values = {key: value or None for key, value in data.model_dump(exclude={"version"}).items()}
        values.update(uid=uid, author=author, eid=eid)
        if eid is None:
            db.execute(text("""
                INSERT INTO evaluacion (sesion_id, motivo, antecedentes, diagnostico_profesional,
                    observaciones, creado_por_id, actualizado_por_id)
                VALUES (:uid, :motivo, :antecedentes, :diagnostico_profesional,
                    :observaciones, :author, :author)
            """), values)
        else:
            updated = db.scalar(text("""
                UPDATE evaluacion SET motivo=:motivo, antecedentes=:antecedentes,
                    diagnostico_profesional=:diagnostico_profesional, observaciones=:observaciones,
                    actualizado_por_id=:author, actualizado_en=now()
                WHERE sesion_id=:uid AND id=:eid RETURNING id
            """), values)
            if not updated:
                raise HTTPException(404, "La evaluación no pertenece a esta sesión.")
        return read(db, uid)


@router.post("/{uid}/evaluaciones", status_code=201)
def create(uid: UUID, data: Evaluation, profile: Profile = Depends(require_profile)):
    return save(uid, data, profile)


@router.put("/{uid}/evaluaciones/{eid}")
def edit(uid: UUID, eid: UUID, data: Evaluation, profile: Profile = Depends(require_profile)):
    return save(uid, data, profile, eid)
