import asyncio
from uuid import uuid4

from sqlalchemy import text

from test_agenda import setup, client, engine, S, C, slot

BASE = "/api/sesiones"


def test_f04_shared_history(setup):
    a, b, p, q, login = setup

    async def check():
        with engine.connect() as db:
            colleague = db.scalar(text("SELECT usuario FROM fisioterapeuta WHERE id=:id"), {"id": b})
        async with client() as c, client() as other:
            assert (await c.post(BASE+"/buscar", json={})).status_code == 401
            await c.post("/api/login", json=login)
            direct = (await c.post(S, json=dict(paciente_id=p, atendio_id=a))).json()["id"]
            assert (await c.post(S+"/"+direct+"/cerrar")).status_code == 200
            booking = (await c.post(C, json=slot(a,p))).json()
            new = await c.post(S, json=dict(paciente_id=p, atendio_id=b, cita_id=booking["id"],
                                            version=1, motivo_sustitucion="Cambio de turno"))
            uid = new.json()["id"]
            path = BASE+"/"+uid
            assert (await other.get(path)).status_code == 401
            assert (await other.post("/api/login", json={**login, "usuario":colleague})).status_code == 200
            record = (await other.get(path)).json()
            assert record["motivo_sustitucion"] == "Cambio de turno"
            assert record["responsable"] == record["programado"] != record["atendio"]
            note = dict(version=1, observaciones="Nota general ficticia")
            saved = await other.patch(path, json=note)
            assert saved.json()["anotado_por"] == record["atendio"]
            assert (await c.patch(path, json=note)).status_code == 409
            evaluation = dict(version=2, motivo="Prueba de movilidad", antecedentes="Antecedente sintético",
                              diagnostico_profesional="Registro manual", observaciones="Primera observación")
            create = path+"/evaluaciones"
            assert (await c.post(create, json={**evaluation,"motivo":"  "})).status_code == 422
            result = await other.post(create, json=evaluation)
            assert result.status_code == 201, result.text
            first = result.json()["evaluaciones"][0]
            assert first["autor"] == record["atendio"]
            assert (await other.post(create, json=evaluation)).status_code == 409
            corrected = {**evaluation, "version":3, "observaciones":"Revisado"}
            assert (await c.put(create+"/"+str(uuid4()), json=corrected)).status_code == 404
            updated = (await c.put(create+"/"+first["id"], json=corrected)).json()["evaluaciones"][0]
            assert updated["autor"] == first["autor"] and updated["editor"] == record["responsable"]
            assert updated["observaciones"] == "Revisado"
            assert (await other.post(create,json=dict(version=4,motivo="Segunda prueba"))).status_code == 201
            assert (await other.post(S+"/"+uid+"/cerrar")).status_code == 409
            assert (await other.post(S+"/"+uid+"/cerrar", json={"version": 1})).status_code == 409
            assert (await other.post(S+"/"+uid+"/cerrar", json={"version": 5})).status_code == 200
            with engine.begin() as db:
                db.execute(text("UPDATE paciente SET activo=false,responsable_id=:owner WHERE id=:p"),
                           {"owner":b,"p":p})
            history = (await c.post(BASE+"/buscar",json=dict(paciente_id=p))).json()
            assert history["total"] == 2 and history["items"][0]["cantidad"] == 2
            assert all("observaciones" not in row for row in history["items"])
            assert (await c.post(BASE+"/buscar",json=dict(paciente_id=q))).json()["total"] == 0
            closed = (await c.get(path)).json()
            assert closed["fin"] and closed["observaciones"] == note["observaciones"]
            assert closed["responsable"] == record["responsable"] and len(closed["evaluaciones"]) == 2
            assert (await c.patch(path, json={**note,"version":5})).status_code == 409
            assert (await c.post(create,json={**evaluation,"version":5})).status_code == 409
            assert (await c.put(create+"/"+first["id"],json={**evaluation,"version":5})).status_code == 409

    asyncio.run(check())


def test_concurrent_evaluation(setup):
    a, _, p, _, login = setup

    async def check():
        async with client() as c:
            await c.post("/api/login",json=login)
            uid = (await c.post(S,json=dict(paciente_id=p,atendio_id=a))).json()["id"]
            path = BASE+"/"+uid
            data = dict(version=1,motivo="Control de doble envío")
            results = await asyncio.gather(*(c.post(path+"/evaluaciones",json=data) for _ in range(2)))
            assert sorted(r.status_code for r in results)==[201,409]
            assert len((await c.get(path)).json()["evaluaciones"]) == 1

    asyncio.run(check())
