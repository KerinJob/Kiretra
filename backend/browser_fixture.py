"""Cuenta efímera para Playwright. Se elimina por UUID, solo con prefijo reservado."""
import json
import secrets
import sys
from uuid import UUID
from sqlalchemy import text
from accounts import update_account
from database import make_engine

if __name__ == "__main__":
    with make_engine().begin() as conn:
        if len(sys.argv) == 1:
            username = "e2e_" + secrets.token_hex(10)
            password = secrets.token_urlsafe(24)
            uid = update_account(conn, "crear", username, "Ana Prueba", password)
            print(json.dumps(dict(id=str(uid), username=username, password=password)))
        else:
            conn.execute(text("""
                DELETE FROM paciente p USING fisioterapeuta f
                WHERE p.responsable_id=f.id AND f.id=:id AND left(f.usuario,4)='e2e_'
                    AND p.apellidos=f.usuario
            """), {"id": UUID(sys.argv[1])})
            conn.execute(text("DELETE FROM fisioterapeuta WHERE id=:id AND left(usuario,4)='e2e_'"),
                         {"id": UUID(sys.argv[1])})
