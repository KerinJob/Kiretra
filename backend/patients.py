"""Directorio de pacientes compartido por los fisioterapeutas activos."""
from datetime import date, datetime
import re
import unicodedata
from uuid import UUID
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from auth import engine, require_profile

router = APIRouter(prefix="/api/pacientes", dependencies=[Depends(require_profile)])
SUMMARY = """SELECT p.id, p.codigo, p.nombres, p.apellidos, p.documento, p.activo,
                    f.nombre AS responsable"""
SOURCE = " FROM paciente p JOIN fisioterapeuta f ON p.responsable_id=f.id"
DETAIL = SUMMARY + """, p.nacimiento, p.telefono, p.responsable_id, p.version, p.creado_en,
    p.actualizado_en, p.antecedentes, f.activo AS responsable_activo""" + SOURCE


def fold(value: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFD", value.casefold())
                   if not unicodedata.combining(ch))


def document_key(value: str) -> str:
    return re.sub(r"[ .-]", "", value).upper()


class Patient(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    nombres: str = Field(min_length=1, max_length=90)
    apellidos: str = Field(min_length=1, max_length=90)
    nacimiento: date | None = None
    documento: str | None = Field(default=None, max_length=32)
    telefono: str | None = Field(default=None, max_length=30)
    antecedentes: str | None = Field(default=None, max_length=2000)
    responsable_id: UUID
    confirmar_homonimo: bool = False

    @field_validator("nombres", "apellidos")
    @classmethod
    def name(cls, value):
        if not any(c.isalpha() for c in value):
            raise ValueError("Nombre inválido")
        return " ".join(value.split())

    @field_validator("documento", "telefono", "nacimiento", "antecedentes", mode="before")
    @classmethod
    def optional(cls, value):
        return None if isinstance(value, str) and not value.strip() else value

    @field_validator("nacimiento")
    @classmethod
    def birth_date(cls, value):
        if value and value > datetime.now(ZoneInfo("America/La_Paz")).date():
            raise HTTPException(422, "La fecha de nacimiento no puede ser futura.")
        return value

    @field_validator("documento")
    @classmethod
    def document(cls, value):
        if value and (not re.fullmatch(r"[A-Za-z0-9 .-]+", value) or not document_key(value)):
            raise HTTPException(422, "Revisa el documento. Usa letras, números, espacios, puntos o guiones.")
        return value

    @field_validator("telefono")
    @classmethod
    def phone(cls, value):
        if value and (not re.fullmatch(r"\+?[0-9 ()-]+", value)
                      or not 6 <= len(re.sub(r"\D", "", value)) <= 15):
            raise HTTPException(422, "El teléfono debe contener entre 6 y 15 dígitos.")
        return value


class Edit(Patient):
    version: int = Field(ge=1)


class State(BaseModel):
    activo: bool
    version: int = Field(ge=1)


class Search(BaseModel):
    texto: str = Field(default="", max_length=180)
    activo: bool | None = True
    responsable_id: UUID | None = None
    pagina: int = Field(default=1, ge=1, le=1000000)


@router.get("/responsables")
def staff():
    with engine.connect() as db:
        return db.execute(text("""
            SELECT id, nombre, usuario FROM fisioterapeuta WHERE activo ORDER BY nombre, usuario
        """)).mappings().all()


@router.post("/buscar")
def search(query: Search):
    # El cuerpo evita registrar documentos o nombres en el historial de URLs.
    term = " ".join(query.texto.split())
    filters = []
    params = {"offset": (query.pagina - 1) * 10}
    if query.activo is not None:
        filters.append("p.activo=:active")
        params["active"] = query.activo
    if query.responsable_id:
        filters.append("p.responsable_id=:owner")
        params["owner"] = query.responsable_id
    if term:
        filters.append("""(strpos(p.nombre_busqueda,:name)>0 OR strpos(p.codigo,:code)>0
                       OR (:doc<>'' AND strpos(p.documento_normalizado,:doc)>0))""")
        params.update(name=fold(term), code=term.upper(), doc=document_key(term))
    where = " WHERE " + " AND ".join(filters) if filters else ""
    with engine.connect() as db:
        total = db.scalar(text("SELECT count(*) FROM paciente p" + where), params)
        items = db.execute(text(SUMMARY + SOURCE + where + """
            ORDER BY p.actualizado_en DESC, p.codigo DESC LIMIT 10 OFFSET :offset
        """), params).mappings().all()
    return {"total": total, "items": items}


def read(db, uid):
    patient = db.execute(text(DETAIL + " WHERE p.id=:id"), {"id": uid}).mappings().first()
    if not patient:
        raise HTTPException(404, "No se encontró la ficha.")
    return patient


@router.get("/{uid}")
def detail(uid: UUID):
    with engine.connect() as db:
        return read(db, uid)


def lock(db, uid, version):
    current = db.execute(text("SELECT * FROM paciente WHERE id=:id FOR UPDATE"),
                         {"id": uid}).mappings().first()
    if not current:
        raise HTTPException(404, "No se encontró la ficha.")
    if current["version"] != version:
        raise HTTPException(409, "La ficha cambió. Vuelve al directorio y ábrela de nuevo.")
    return current


def save(data: Patient, uid: UUID | None = None):
    params = data.model_dump(exclude={"confirmar_homonimo", "version"})
    name = fold(f"{data.nombres} {data.apellidos}")
    params.update(nombre_busqueda=name,
                  documento_normalizado=document_key(data.documento or "") or None)
    try:
        with engine.begin() as db:
            current = lock(db, uid, data.version) if isinstance(data, Edit) else None
            if not db.scalar(text("SELECT activo FROM fisioterapeuta WHERE id=:responsable_id FOR SHARE"), params):
                raise HTTPException(422, "Selecciona un fisioterapeuta activo.")
            if not data.confirmar_homonimo and (not current or current["nombre_busqueda"] != name):
                match = db.scalar(text("SELECT codigo FROM paciente WHERE nombre_busqueda=:name LIMIT 1"),
                                  {"name": name})
                if match:
                    raise HTTPException(409, {"tipo": "homonimo", "codigo": match})
            if uid:
                db.execute(text("""
                    UPDATE paciente SET nombres=:nombres, apellidos=:apellidos,
                        nombre_busqueda=:nombre_busqueda, nacimiento=:nacimiento,
                        documento=:documento, documento_normalizado=:documento_normalizado,
                        telefono=:telefono, responsable_id=:responsable_id,
                        antecedentes=:antecedentes,
                        version=version+1, actualizado_en=now() WHERE id=:id
                """), {**params, "id": uid})
            else:
                uid = db.scalar(text("""
                    INSERT INTO paciente (nombres, apellidos, nombre_busqueda, nacimiento,
                        documento, documento_normalizado, telefono, responsable_id, antecedentes)
                    VALUES (:nombres, :apellidos, :nombre_busqueda, :nacimiento,
                        :documento, :documento_normalizado, :telefono, :responsable_id, :antecedentes)
                    RETURNING id
                """), params)
            return read(db, uid)
    except IntegrityError as exc:
        if getattr(exc.orig.diag, "constraint_name", "") == "paciente_documento_normalizado_key":
            raise HTTPException(409, "Este documento ya tiene una ficha. Revisa también los pacientes inactivos.") from None
        raise


@router.post("", status_code=201)
def create(data: Patient):
    return save(data)


@router.put("/{uid}")
def edit(uid: UUID, data: Edit):
    return save(data, uid)


@router.patch("/{uid}/estado")
def set_state(uid: UUID, data: State):
    with engine.begin() as db:
        lock(db, uid, data.version)
        db.execute(text("""
            UPDATE paciente SET activo=:active, version=version+1, actualizado_en=now()
            WHERE id=:id
        """), {"id": uid, "active": data.activo})
        return read(db, uid)
