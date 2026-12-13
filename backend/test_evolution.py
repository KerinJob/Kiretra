import asyncio
import sys
from uuid import UUID

from sqlalchemy import text

from test_agenda import setup, client, engine


def seed(db, owner, patient):
    access = db.scalar(text("SELECT id FROM acceso WHERE fisioterapeuta_id=:a LIMIT 1"), {"a":owner})
    ids = []
    for date, readings in [
        ("2026-11-01", [(1,"D",100.25),(2,"D",0),(3,"D",None)]),
        ("2026-11-08", [(1,"I",48)]),
        ("2026-11-15", [(1,"D",85.75)]),
        ("2026-11-22", [(1,"D",85.75)]),
    ]:
        t = date+" 10:00:00-04"
        sid = db.scalar(text("""
            INSERT INTO sesion(paciente_id,responsable_id,atendio_id,inicio,fin)
            VALUES (:p,:a,:a,:t,:t) RETURNING id
        """),dict(p=patient,a=owner,t=t))
        eid = db.scalar(text("""
            INSERT INTO evaluacion(sesion_id,motivo,creado_por_id,actualizado_por_id)
            VALUES (:s,'Control de movilidad',:a,:a) RETURNING id
        """),dict(s=sid,a=owner))
        for rep, side, angle in readings:
            args = dict(e=eid,a=owner,access=access,n=rep,side=side,angle=angle)
            args["auth"] = db.scalar(text("""
                INSERT INTO autorizacion_captura(evaluacion_id,acceso_id,movimiento_id,lado,
                    repeticion,referencia,version_sesion,modalidad)
                SELECT :e,:access,id,:side,:n,'TEST-07',1,'habitual' FROM movimiento WHERE codigo='flexion_codo'
                RETURNING id
            """), args)
            args["mid"] = db.scalar(text("""
                INSERT INTO medicion(evaluacion_id,movimiento_id,lado,repeticion)
                SELECT :e,movimiento_id,:side,:n FROM autorizacion_captura WHERE id=:auth RETURNING id
            """),args)
            ids.append(str(args["mid"]))
            confirmed = angle is not None
            db.execute(text("""
                INSERT INTO intento(medicion_id,autorizacion_id,numero,estado,modelo,algoritmo,protocolo,
                    formato,giro,espejo,duracion_ms,fotogramas,validos,cuadro,tiempo_ms,angulo,
                    confirmado_por_id,confirmado_en)
                VALUES (:mid,:auth,1,:status,'test','test','test','video/mp4',0,false,200,2,2,
                    :frame,:frame,:angle,:author,:stamp)
            """),dict(**args,status="confirmado" if confirmed else "revisable",
                      frame=0 if confirmed else None,author=owner if confirmed else None,
                      stamp=t if confirmed else None))
    return ids


def test_i03(setup):
    a, _, patient, other, login = setup

    async def run():
        async with client() as c:
            base = "/api/pacientes/"+patient
            assert (await c.get(base+"/evolucion")).status_code == 401
            assert (await c.post(base+"/comparar",json={})).status_code == 401
            await c.post("/api/login",json=login)
            assert (await c.get(base+"/evolucion")).json() == []
            with engine.begin() as db:
                first, zero, pending, left, later, last = seed(db,a,patient)
                foreign = seed(db,a,other)[0]
                db.execute(text("UPDATE paciente SET activo=false WHERE id=:p"),{"p":patient})
            rows = (await c.get(base+"/evolucion")).json()
            assert [x["id"] for x in rows] == [first,zero,left,later,last]
            async def compare(x,y):
                return await c.post(base+"/comparar",json=dict(primera=x,segunda=y))
            for bad in [pending,left,foreign,later]:
                assert (await compare(bad,later)).status_code == 422
            assert (await compare(first,zero)).status_code == 422
            result = (await compare(later,first)).json()
            assert result["anterior"]["id"] == first and result["diferencia"] == -14.5
            assert (await compare(zero,later)).json()["diferencia"] == 85.75
            assert (await compare(later,last)).json()["diferencia"] == 0
            with engine.begin() as db:
                db.execute(text("""UPDATE medicion SET movimiento_id=(
                    SELECT id FROM movimiento WHERE codigo='abduccion_hombro') WHERE id=:id"""),{"id":last})
            assert (await compare(first,last)).status_code == 422
    asyncio.run(run())


if __name__ == "__main__":
    owner, patient = map(UUID,sys.argv[1:])
    with engine.begin() as db:
        if not db.scalar(text("""
            SELECT 1 FROM paciente p JOIN fisioterapeuta f ON f.id=p.responsable_id
            WHERE p.id=:p AND f.id=:a AND left(f.usuario,4)='e2e_' AND p.apellidos=f.usuario
        """),dict(p=patient,a=owner)):
            raise ValueError("Solo se permiten fichas de prueba.")
        seed(db,owner,patient)
