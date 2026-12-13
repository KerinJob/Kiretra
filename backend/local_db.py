"""Manage only the dedicated Kiretra development cluster."""
import os
import secrets
import subprocess
import sys
from pathlib import Path

HOME = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Kiretra"
DATA = HOME / "postgres17"
PASSWORD = HOME / "owner.secret"
APP_PASSWORD = HOME / "app.secret"
PORT = 55432


def run(*args: str, **kwargs) -> None:
    subprocess.run(args, check=True, **kwargs)


def secret(path: Path) -> str:
    if not path.exists():
        with path.open("x", encoding="ascii") as f:
            f.write(secrets.token_hex(32))
    return path.read_text(encoding="ascii").strip()


def start() -> None:
    HOME.mkdir(exist_ok=True)
    if not DATA.exists():
        secret(PASSWORD)
        run("initdb", "-D", str(DATA), "-U", "kiretra_owner", "--encoding=UTF8",
            "--locale=C", "--auth=scram-sha-256", "--pwfile", str(PASSWORD))
    if not PASSWORD.is_file() or not (DATA / "PG_VERSION").is_file():
        raise RuntimeError("Revisa la instalación local en " + str(HOME))
    ctl = ["pg_ctl", "-D", str(DATA)]
    if subprocess.run([*ctl, "status"], stdout=subprocess.DEVNULL).returncode:
        run(*ctl, "-l", str(HOME / "postgres.log"), "-o",
            f"-h 127.0.0.1 -p {PORT}", "-w", "start")
    import psycopg
    from psycopg import sql

    with psycopg.connect(host="127.0.0.1", port=PORT, user="kiretra_owner",
                         password=PASSWORD.read_text().strip(), dbname="postgres",
                         autocommit=True) as db:
        if not db.execute("SELECT 1 FROM pg_roles WHERE rolname='kiretra'").fetchone():
            db.execute(sql.SQL("CREATE ROLE kiretra LOGIN PASSWORD {}").format(
                sql.Literal(secret(APP_PASSWORD))))
        if not db.execute("SELECT 1 FROM pg_database WHERE datname='kiretra'").fetchone():
            db.execute("CREATE DATABASE kiretra OWNER kiretra")


if __name__ == "__main__":
    if sys.argv[1:] == ["start"]:
        start()
    elif sys.argv[1:] == ["stop"]:
        run("pg_ctl", "-D", str(DATA), "-w", "stop")
    else:
        sys.exit("Uso: python local_db.py start | stop")
