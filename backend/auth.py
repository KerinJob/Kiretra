from hashlib import sha256
import secrets
from threading import BoundedSemaphore

from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field, SecretStr
from sqlalchemy import text

from accounts import hasher
from database import make_engine

engine = make_engine()
COOKIE = "kiretra_session"
TTL = 8 * 3600
dummy_hash = hasher.hash(secrets.token_urlsafe(32))
slots = BoundedSemaphore(2)
router = APIRouter(prefix="/api")


class Login(BaseModel):
    usuario: str = Field(min_length=1, max_length=48)
    clave: SecretStr = Field(min_length=1, max_length=128)


class Profile(BaseModel):
    usuario: str
    nombre: str


def digest(token: str) -> str:
    return sha256(token.encode()).hexdigest()


def require_profile(request: Request) -> Profile:
    token = request.cookies.get(COOKIE)
    if token:
        with engine.connect() as conn:
            row = conn.execute(text("""
                SELECT f.usuario, f.nombre FROM acceso a
                JOIN fisioterapeuta f ON f.id=a.fisioterapeuta_id
                WHERE a.token_hash=:hash AND NOT a.revocado AND a.expira>now() AND f.activo
            """), {"hash": digest(token)}).mappings().first()
        if row:
            return Profile(**row)
    raise HTTPException(401, "Inicia sesión para continuar.")


@router.post("/login")
def login(data: Login, response: Response, request: Request) -> Profile:
    if not slots.acquire(blocking=False):
        raise HTTPException(429, "Vuelve a intentarlo en unos segundos.")
    try:
        with engine.begin() as conn:
            row = conn.execute(text("""
                SELECT id, usuario, nombre, password_hash, activo
                FROM fisioterapeuta WHERE usuario=:user FOR SHARE
            """), {"user": data.usuario.strip().lower()}).mappings().first()
            try:
                hasher.verify(row["password_hash"] if row else dummy_hash, data.clave.get_secret_value())
            except VerifyMismatchError:
                row = None
            if not row or not row["activo"]:
                raise HTTPException(401, "Usuario o contraseña incorrectos.")
            previous = request.cookies.get(COOKIE)
            if previous:
                revoke(conn, previous)
            token = secrets.token_urlsafe(32)
            conn.execute(text("""
                INSERT INTO acceso (fisioterapeuta_id, token_hash, expira)
                VALUES (:uid, :hash, now() + make_interval(secs => :ttl))
            """), {"uid": row["id"], "hash": digest(token), "ttl": TTL})
    finally:
        slots.release()
    response.set_cookie(COOKIE, token, max_age=TTL, httponly=True, samesite="strict",
                        secure=request.url.scheme == "https")
    return Profile(usuario=row["usuario"], nombre=row["nombre"])


def revoke(conn, token: str) -> None:
    conn.execute(text("UPDATE acceso SET revocado=true WHERE token_hash=:hash"),
                 {"hash": digest(token)})


@router.post("/logout", status_code=204)
def logout(request: Request, response: Response) -> None:
    token = request.cookies.get(COOKIE)
    if token:
        with engine.begin() as conn:
            revoke(conn, token)
    response.delete_cookie(COOKIE, httponly=True, samesite="strict")


@router.get("/me")
def profile(user: Profile = Depends(require_profile)) -> Profile:
    return user
