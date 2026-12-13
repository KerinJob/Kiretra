"""Administración exclusiva desde el equipo local."""
import argparse
from getpass import getpass
import re

from argon2 import PasswordHasher
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from database import make_engine

hasher = PasswordHasher()


def update_account(conn, action: str, username: str, name: str = "", password: str = ""):
    user = username.lower().strip()
    if not re.fullmatch(r"[a-z0-9._-]{3,48}", user):
        raise ValueError("Usuario de 3 a 48 caracteres. Usa letras sin tilde, números, punto, guion o guion bajo.")
    params = {"user": user, "name": name.strip()}
    if action in ("crear", "clave"):
        if not 12 <= len(password) <= 128 or not password.strip():
            raise ValueError("Usa entre 12 y 128 caracteres para la contraseña.")
        params["hash"] = hasher.hash(password)
    if action == "crear":
        if not 1 <= len(name.strip()) <= 120:
            raise ValueError("Indica el nombre del profesional con --nombre (máximo 120 caracteres).")
        return conn.scalar(text("""
            INSERT INTO fisioterapeuta (usuario, nombre, password_hash)
            VALUES (:user, :name, :hash) RETURNING id
        """), params)
    stmt = {
        "clave": "UPDATE fisioterapeuta SET password_hash=:hash WHERE usuario=:user RETURNING id",
        "activar": "UPDATE fisioterapeuta SET activo=true WHERE usuario=:user RETURNING id",
        "desactivar": "UPDATE fisioterapeuta SET activo=false WHERE usuario=:user RETURNING id",
    }[action]
    uid = conn.scalar(text(stmt), params)
    if not uid:
        raise ValueError("Usuario inexistente.")
    if action != "activar":
        conn.execute(text("UPDATE acceso SET revocado=true WHERE fisioterapeuta_id=:uid"), {"uid": uid})
    return uid


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=["crear", "clave", "activar", "desactivar"])
    parser.add_argument("usuario")
    parser.add_argument("--nombre", default="")
    args = parser.parse_args()
    password = ""
    if args.accion in ("crear", "clave"):
        password = getpass("Contraseña (12 a 128 caracteres): ")
        if password != getpass("Repetir contraseña: "):
            parser.error("Las contraseñas no coinciden.")
    try:
        with make_engine().begin() as connection:
            update_account(connection, args.accion, args.usuario, args.nombre, password)
    except IntegrityError:
        parser.error("El usuario ya existe.")
    except ValueError as exc:
        parser.error(str(exc))
    print("Cuenta actualizada.")
