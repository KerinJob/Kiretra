import asyncio
from datetime import datetime, timedelta
from uuid import uuid4

import pytest
from sqlalchemy import text

from agenda import TZ, engine
from accounts import update_account
from test_auth import client

ROOT = "/api/agenda"
C = ROOT + "/citas"
S = ROOT + "/sesiones"


@pytest.fixture
def setup():
    names = ["test_" + uuid4().hex for _ in range(2)]
    password = uuid4().hex
    with engine.begin() as db:
        a, b = [str(update_account(db, "crear", name, "Fisio " + name[-4:], password)) for name in names]
        p, q = [str(db.scalar(text("""
            INSERT INTO paciente(nombres,apellidos,nombre_busqueda,responsable_id)
            VALUES ('Luz',:name,:search,:owner) RETURNING id
        """), {"name": name, "search":"luz "+name, "owner": a})) for name in names]
    try:
        yield a, b, p, q, dict(usuario=names[0], clave=password)
    finally:
        with engine.begin() as db:
            db.execute(text("""DELETE FROM medicion c USING evaluacion e, sesion s
                               WHERE c.evaluacion_id=e.id AND e.sesion_id=s.id AND s.paciente_id IN (:p,:q)"""),
                       dict(p=p,q=q))
            db.execute(text("""DELETE FROM autorizacion_captura c USING evaluacion e, sesion s
                               WHERE c.evaluacion_id=e.id AND e.sesion_id=s.id AND s.paciente_id IN (:p,:q)"""),
                       dict(p=p,q=q))
            db.execute(text("DELETE FROM video_paciente WHERE paciente_id IN (:p,:q)"),dict(p=p,q=q))
            db.execute(text("""DELETE FROM evaluacion e USING sesion s
                               WHERE e.sesion_id=s.id AND s.paciente_id IN (:p,:q)"""), dict(p=p,q=q))
            for table in ("sesion", "cita"):
                db.execute(text(f"DELETE FROM {table} WHERE paciente_id IN (:p,:q)"), dict(p=p,q=q))
            db.execute(text("DELETE FROM paciente WHERE id IN (:p,:q)"), dict(p=p,q=q))
            db.execute(text("DELETE FROM fisioterapeuta WHERE id IN (:a,:b)"), dict(a=a,b=b))


def slot(owner, patient):
    return dict(paciente_id=patient, programado_id=owner, fecha=datetime.now(TZ).date().isoformat(),
                inicio="09:00", fin="10:00")


def test_f03(setup):
    a, b, p, q, login = setup

    async def check():
        async with client() as c:
            booking = slot(a,p)
            assert (await c.post(C,json=booking)).status_code == 401
            await c.post("/api/login",json=login)
            assert (await c.post(C,json={**booking,"fin":"08:00"})).status_code == 422
            first = await c.post(C,json=booking)
            assert first.status_code == 201, first.text
            key = C + "/" + first.json()["id"]
            assert (await c.post(C,json=slot(a,q))).status_code == 409
            assert (await c.post(C,json=slot(b,p))).status_code == 409
            assert (await c.post(C,json=slot(b,q))).status_code == 201
            assert (await c.post(C,json={**booking,"inicio":"10:00","fin":"11:00"})).status_code == 201
            move = dict(programado_id=a,fecha=booking["fecha"],inicio="10:30",fin="11:30",version=1)
            assert (await c.put(key,json=move)).status_code == 409
            assert (await c.put(key,json={**move,"inicio":"11:00"})).status_code == 200
            assert (await c.patch(key,json={"version":1,"estado":"cancelada"})).status_code == 409
            assert (await c.patch(key,json={"version":2,"estado":"cancelada"})).status_code == 200
            assert (await c.post(C,json={**booking,"inicio":"11:00","fin":"11:30"})).status_code == 201
            result = await c.get(ROOT,params=dict(desde=booking["fecha"],dias=7,profesional=a))
            assert result.status_code == 200, result.text
            assert len(result.json()) == 3 and all(not x["sesion_id"] for x in result.json())
            past = (datetime.now(TZ).date()-timedelta(days=1)).isoformat()
            previous = (await c.post(C,json={**booking,"fecha":past})).json()
            assert (await c.patch(C+"/"+previous["id"],json=dict(version=1,estado="inasistencia"))).status_code==200

    asyncio.run(check())


def test_double_booking(setup):
    a, b, p, q, login = setup

    async def check():
        async with client() as c:
            await c.post("/api/login",json=login)
            responses = await asyncio.gather(*(c.post(C,json=slot(a,x)) for x in (p,q)))
            assert sorted(r.status_code for r in responses)==[201,409]

    asyncio.run(check())


def test_open_close_and_walk_in(setup):
    a, b, p, q, login = setup

    async def check():
        async with client() as c:
            await c.post("/api/login",json=login)
            booking = slot(a,p)
            linked = (await c.post(C,json=booking)).json()
            data = dict(paciente_id=p,atendio_id=b,cita_id=linked["id"],version=1)
            assert (await c.post(S,json={**data,"paciente_id":q})).status_code==409
            assert (await c.post(S,json=data)).status_code==422
            data["motivo_sustitucion"]="Reemplazo de prueba"
            res = await c.post(S,json=data)
            assert res.status_code==201 and res.json()["responsable_id"]==a
            assert (await c.post(S,json=data)).status_code==409
            assert (await c.post(S,json=dict(paciente_id=q,atendio_id=b,motivo_sustitucion="Relevo"))).status_code==409
            close = S+"/"+res.json()["id"]+"/cerrar"
            assert (await c.post(close)).status_code==200
            assert (await c.post(close)).status_code==409
            direct = await c.post(S,json=dict(paciente_id=q,atendio_id=a))
            assert direct.status_code==201 and direct.json()["cita_id"] is None
            rows = (await c.get(ROOT,params=dict(desde=booking["fecha"],profesional=a))).json()
            assert {x["estado"] for x in rows}=={"completada","en_atencion"}
            assert (await c.post(S+"/"+direct.json()["id"]+"/cerrar")).status_code==200

    asyncio.run(check())
