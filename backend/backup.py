"""Copias locales de Kiretra. Nunca sustituye una base existente."""
import argparse
from contextlib import contextmanager
from hashlib import file_digest
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from uuid import uuid4

from alembic import command
from alembic.config import Config
import psycopg
from psycopg import sql
from sqlalchemy import create_engine, URL

from local_db import HOME, PORT, APP_PASSWORD, PASSWORD

HOST = "127.0.0.1"
ROOT = HOME / "respaldos"


def connect(name: str, admin=False):
    return psycopg.connect(host=HOST, port=PORT, dbname=name, connect_timeout=5,
                           user="kiretra_owner" if admin else "kiretra",
                           password=(PASSWORD if admin else APP_PASSWORD).read_text().strip(),
                           autocommit=True)


@contextmanager
def isolated(keep=False):
    name = "kiretra_rec_" + uuid4().hex
    with connect("postgres", admin=True) as db:
        db.execute(sql.SQL("CREATE DATABASE {} OWNER kiretra TEMPLATE template0").format(sql.Identifier(name)))
        try:
            yield name
        except BaseException:
            keep = False
            raise
        finally:
            if not keep:
                db.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))


def tool(name: str, database: str, *args):
    # Las utilidades reciben el secreto únicamente en el entorno de su proceso.
    env = {k:v for k,v in os.environ.items() if not k.upper().startswith("PG")}
    env["PGPASSWORD"] = APP_PASSWORD.read_text().strip()
    subprocess.run([name, "-h", HOST, "-p", str(PORT), "-U", "kiretra", "-w", "-d", database,
                    "--no-owner", "--no-privileges", *args], env=env, check=True)


def digest(path: Path):
    with path.open("rb") as stream:
        return file_digest(stream,"sha256").hexdigest()


def dump(name: str, folder: Path):
    path = folder / (uuid4().hex + ".dump")
    tool("pg_dump", name, "-Fc", "--exclude-table-data=public.archivo_video", "-f", str(path))
    path.with_suffix(".sha256").write_text(digest(path),encoding="ascii")
    return path


def restore(path: Path, name: str):
    if path.suffix != ".dump" or digest(path) != path.with_suffix(".sha256").read_text().strip():
        raise ValueError("La copia no coincide con su suma SHA-256.")
    tool("pg_restore", name, "--exit-on-error", "--single-transaction", str(path))
    with connect(name) as db:
        db.execute("UPDATE acceso SET revocado=true WHERE NOT revocado")


def populate(name: str):
    engine = create_engine(URL.create("postgresql+psycopg", username="kiretra",
        password=APP_PASSWORD.read_text().strip(), host=HOST, port=PORT, database=name))
    try:
        cfg = Config(str(Path(__file__).with_name("alembic.ini")))
        cfg.attributes["engine"] = engine
        command.upgrade(cfg,"head")
    finally:
        engine.dispose()
    with connect(name) as db, db.transaction():
        db.execute("""
            INSERT INTO fisioterapeuta(usuario,nombre,password_hash,activo)
            VALUES ('ensayo','Profesional ficticio','sin acceso',false);
            INSERT INTO acceso(fisioterapeuta_id,token_hash,expira)
            SELECT id,repeat('0',64),now() FROM fisioterapeuta;
            INSERT INTO paciente(nombres,apellidos,nombre_busqueda,responsable_id)
            SELECT 'Paciente','Ficticio','paciente ficticio',id FROM fisioterapeuta;
            INSERT INTO cita(paciente_id,programado_id,inicio,fin,estado)
            SELECT id,responsable_id,now()-interval '1 hour',now(),'completada' FROM paciente;
            INSERT INTO sesion(paciente_id,cita_id,responsable_id,atendio_id,inicio,fin)
            SELECT paciente_id,id,programado_id,programado_id,inicio,fin FROM cita;
            INSERT INTO evaluacion(sesion_id,motivo,creado_por_id,actualizado_por_id)
            SELECT id,'Ensayo',atendio_id,atendio_id FROM sesion;
            INSERT INTO autorizacion_captura(evaluacion_id,acceso_id,movimiento_id,lado,
                referencia,version_sesion,modalidad)
            SELECT e.id,a.id,m.id,'I','TEST-08',1,'habitual'
            FROM evaluacion e CROSS JOIN acceso a CROSS JOIN movimiento m;
            INSERT INTO medicion(evaluacion_id,movimiento_id,lado,repeticion)
            SELECT evaluacion_id,movimiento_id,lado,1 FROM autorizacion_captura;
            INSERT INTO video_paciente(paciente_id,autor_id,referencia,movimiento_id,lado,formato,duracion_ms)
            SELECT p.id,p.responsable_id,'TEST-08',m.id,'I','video/mp4',200 FROM paciente p
            CROSS JOIN movimiento m WHERE m.codigo='flexion_codo';
            INSERT INTO archivo_video(video_id,contenido) SELECT id,'test'::bytea FROM video_paciente;
            INSERT INTO intento(medicion_id,autorizacion_id,numero,estado,modelo,algoritmo,
                protocolo,formato,giro,espejo,incidencias)
            SELECT m.id,c.id,1,'fallido','test','test','test','video/mp4',0,false,'{"sin_persona": 2}'
            FROM medicion m JOIN autorizacion_captura c USING (movimiento_id);
            INSERT INTO intento(medicion_id,autorizacion_id,numero,motivo,estado,modelo,algoritmo,
                protocolo,formato,giro,espejo,duracion_ms,fotogramas,validos,cuadro,tiempo_ms,
                angulo,confirmado_por_id,confirmado_en)
            SELECT m.id,c.id,2,'encuadre','confirmado','test','test','test','video/mp4',0,false,
                200,2,2,0,0,CASE WHEN v.codigo='flexion_codo' THEN 0 ELSE 85.5 END,f.id,now()
            FROM medicion m JOIN autorizacion_captura c USING (movimiento_id)
            JOIN movimiento v ON v.id=m.movimiento_id CROSS JOIN fisioterapeuta f;
        """)


def snapshot(name: str):
    with connect(name) as db:
        tables = db.execute("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY 1")
        counts = {t:db.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(t))).fetchone()[0]
                  for t, in tables}
        links = db.execute("""
            SELECT p.id,p.codigo,c.id,s.id,e.id,m.id,v.codigo,m.lado,m.repeticion,
                   i.id,i.numero,i.angulo,i.estado,i.incidencias,i.confirmado_por_id,i.tiempo_ms,
                   g.id,a.fisioterapeuta_id
            FROM paciente p JOIN cita c ON c.paciente_id=p.id
            JOIN sesion s ON s.cita_id=c.id AND s.paciente_id=p.id
            JOIN evaluacion e ON e.sesion_id=s.id JOIN medicion m ON m.evaluacion_id=e.id
            JOIN movimiento v ON v.id=m.movimiento_id JOIN intento i ON i.medicion_id=m.id
            JOIN autorizacion_captura g ON g.id=i.autorizacion_id AND g.evaluacion_id=e.id
                AND g.movimiento_id=m.movimiento_id AND g.lado=m.lado AND g.repeticion=m.repeticion
            JOIN acceso a ON a.id=g.acceso_id ORDER BY i.id
        """).fetchall()
        version = db.execute("SELECT version_num FROM alembic_version").fetchone()[0]
        sequence = db.execute("SELECT last_value,is_called FROM paciente_codigo_seq").fetchone()
        return counts,links,version,sequence


def rehearse():
    with TemporaryDirectory(dir=HOME) as folder, isolated() as source, isolated() as target:
        populate(source)
        before = snapshot(source)
        path = dump(source, Path(folder))
        original = path.read_bytes()
        path.write_bytes(original+b"x")
        try:
            restore(path,target)
        except ValueError:
            path.write_bytes(original)
        else:
            raise RuntimeError("Se aceptó una copia alterada.")
        restore(path,target)
        if before[0]["archivo_video"] != 1:
            raise RuntimeError("Falta el archivo sintético de control.")
        before[0]["archivo_video"] = 0  # Los respaldos clínicos excluyen el contenido de video.
        if before != snapshot(target) or len(before[1]) != 4:
            raise RuntimeError("No coinciden los datos recuperados.")
        with connect(target) as db:
            if db.execute("SELECT count(*) FROM acceso WHERE NOT revocado").fetchone()[0]:
                raise RuntimeError("Quedaron accesos sin revocar.")
        print("Esquema",before[2],"· Conteos y cuatro vínculos verificados",before[0])
    print("Ensayo finalizado. Se retiraron ambas bases y la copia ficticia.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action",required=True)
    sub.add_parser("ensayar")
    sub.add_parser("crear")
    sub.add_parser("restaurar").add_argument("archivo",type=Path)
    args = parser.parse_args()
    if args.action == "ensayar":
        rehearse()
    elif args.action == "crear":
        ROOT.mkdir(parents=True,exist_ok=True)
        print("Copia local",dump("kiretra",ROOT).resolve())
    else:
        with isolated(keep=True) as target:
            restore(args.archivo,target)
            with connect(target) as db:
                version = db.execute("SELECT version_num FROM alembic_version").fetchone()[0]
            print("Base recuperada",target,"· Esquema",version)
