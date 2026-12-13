import asyncio
from io import BytesIO
from threading import Event
from uuid import uuid4

import av
import numpy as np
import pytest
from sqlalchemy import text

from clip import MAX_BYTES, InvalidClip, analyze_clip, overlay_frame
from auth import COOKIE
from test_pose import example, sample
from test_agenda import setup, client, engine, S, C, slot
from vision_check import sample_image


def video(codec="libvpx", frames=4, image=None, rate=10):
    buf = BytesIO()
    image = np.zeros((240, 320, 3), dtype=np.uint8) if image is None else image
    with av.open(buf, mode="w", format="mp4" if codec=="libx264" else "webm") as out:
        stream = out.add_stream(codec, rate=rate)
        stream.width, stream.height = image.shape[1], image.shape[0]
        stream.pix_fmt = "yuv420p"
        for i in range(frames):
            frame = av.VideoFrame.from_ndarray(image, format="bgr24")
            frame.pts = i
            out.mux(stream.encode(frame))
        out.mux(stream.encode())
    return buf.getvalue()


def test_overlay_only_selected_points_and_zero():
    observed = sample([example()])
    assert overlay_frame(observed, "flexion_codo", "I") == {
        "tiempo_ms": 0, "angulo": 0, "calidad": 1, "incidencia": None,
        "puntos": [[.7, .2], [.8, .2], [.9, .2]],
    }
    assert overlay_frame(observed, "abduccion_hombro", "I")["puntos"] == [
        [.7, .8], [.7, .2], [.8, .2],
    ]
    body = example()
    body[16].visibility = 0.25
    missing = overlay_frame(sample([body]), "flexion_codo", "D")
    assert missing["angulo"] is None and missing["puntos"] is None
    assert missing["incidencia"] == "confianza_insuficiente"


def test_validation():
    def process(raw, mime="video/webm"):
        return analyze_clip(BytesIO(raw), mime, "flexion_codo", "D", 90, False, Event())

    for bad in [b"not a video", b"\x1aE\xdf\xa3webm", video(frames=1),
                video(frames=32,rate=1), video(image=np.zeros((64,64,3),dtype=np.uint8))]:
        with pytest.raises(InvalidClip):
            process(bad)
    with pytest.raises(InvalidClip):
        process(video(), "video/mp4")
    result=process(video())
    assert (result["ancho"],result["alto"])==(240,320)
    assert result["validos"]==0 and result["incidencias"]=={"sin_persona":4}


def test_capture(setup):
    a, _, p, _, login=setup
    base="/api/capturas/autorizar"

    async def run():
        async with client() as c, client() as other:
            assert (await c.post(base,json={})).status_code==401
            await c.post("/api/login",json=login)
            await other.post("/api/login",json=login)
            booking = (await c.post(C, json=slot(a,p))).json()
            uid=(await c.post(S,json=dict(paciente_id=p,atendio_id=a,cita_id=booking["id"],version=1))).json()["id"]
            session=(await c.post("/api/sesiones/"+uid+"/evaluaciones",
                                  json=dict(motivo="Prueba",version=1))).json()
            data=dict(evaluacion_id=session["evaluaciones"][0]["id"],version=session["version"],
                      movimiento="abduccion_hombro",lado="I",referencia="P-01-TEST",
                      consentimiento=True,supervision=True)
            for invalid in [dict(consentimiento=False),dict(supervision=False),dict(referencia="  "),
                            dict(lado="A"),dict(movimiento="rodilla")]:
                assert (await c.post(base,json={**data,**invalid})).status_code==422
            assert (await c.post(base,json={**data,"evaluacion_id":str(uuid4())})).status_code==404
            assert (await c.post(base,json={**data,"version":1})).status_code==409
            auth=await c.post(base,json=data)
            assert auth.status_code==201, auth.text
            url="/api/capturas/"+auth.json()["id"]+"/analizar"
            headers={"Content-Type":"video/mp4"}
            assert (await other.post(url,content=b"x",headers=headers)).status_code==409
            assert (await c.post(url,content=b"x")).status_code==415
            assert (await c.post(url,content=b"",headers=headers)).status_code==422
            assert (await c.post(url,content=b"x",headers=headers)).status_code==422
            assert (await c.post(url,content=b"x",headers={**headers,"Content-Length":str(MAX_BYTES+1)})).status_code==413
            assert (await c.post(url+"?giro=91",content=b"x",headers=headers)).status_code==422
            raw=video("libx264",image=sample_image()[:666])
            result=await c.post(url,content=raw,headers=headers)
            assert result.status_code==200,result.text
            assert result.json()["validos"]==4 and "angulo" not in result.text
            assert "cuadros" not in result.json()
            for repetition, mode in enumerate(("habitual", "piloto"), 1):
                grant = await c.post(base, json={**data, "modalidad": mode, "repeticion": repetition})
                endpoint = "/api/capturas/"+grant.json()["id"]+"/analizar"
                allow = dict(headers)
                if mode == "piloto":
                    blocked = await c.post(endpoint, content=raw, headers=headers)
                    assert blocked.status_code == 409 and "cuadros" not in blocked.text
                    allow["X-Referencia-Anotada"] = "1"
                if repetition == 1:
                    invalid = await c.post(endpoint, content=b"bad", headers=allow)
                    assert invalid.status_code == 422
                    assert (await c.post(endpoint, content=raw, headers=allow)).status_code == 409
                    failed = await c.post(endpoint+"?motivo=tecnico", content=video("libx264"), headers=allow)
                    assert failed.json()["validos"] == 0
                    assert failed.json()["numero"] == 2
                    endpoint += "?motivo=encuadre"
                trace = await c.post(endpoint, content=raw, headers=allow)
                assert trace.status_code == 200, trace.text
                report = trace.json()
                assert report["referencias"] == ["cadera","hombro","codo"]
                assert report["lado"] == "I"
                assert [r["tiempo_ms"] for r in report["cuadros"]] == [0,100,200,300]
                assert all(len(r["puntos"]) == 3 and 0 <= r["angulo"] <= 180
                           for r in report["cuadros"])
                assert report["ventanas"] == []
                frame = report["cuadros"][1]
                assert 0.7 <= frame["calidad"] <= 1
                confirm = endpoint.replace("/analizar", "/confirmar")
                choice = {"comprobante": frame["comprobante"], "intento_id": report["intento_id"]}
                assert (await other.post(confirm,json=choice)).status_code == 409
                if repetition == 2:
                    old = choice
                    revised = (await c.post(endpoint+"?motivo=revision",content=raw,headers=allow)).json()
                    assert (await c.post(confirm,json=old)).status_code == 409
                    choice = dict(intento_id=revised["intento_id"], comprobante=revised["cuadros"][1]["comprobante"])
                    assert (await c.post(confirm,json={**old,"intento_id":choice["intento_id"]})).status_code == 409
                    frame = revised["cuadros"][1]
                checked = await c.post(confirm, json=choice)
                assert checked.json() == dict(cuadro=1, tiempo_ms=100, angulo=frame["angulo"],
                                              movimiento="abduccion_hombro", lado="I", repeticion=repetition,
                                              numero=3 if repetition == 1 else 2, intento_id=choice["intento_id"])
                assert (await c.post(confirm, json=choice)).status_code == 409
                assert (await c.post(endpoint, content=raw, headers=allow)).status_code == 409
                assert (await c.post(confirm, json={**choice,"comprobante":"1"+frame["comprobante"]})).status_code == 409
                assert (await c.post(confirm, json={**choice, "angulo":13})).status_code == 422
            with engine.begin() as db:
                db.execute(text("UPDATE autorizacion_captura SET expira=now() WHERE id=:id"),
                           {"id":auth.json()["id"]})
            assert (await c.post(url,content=raw,headers=headers)).status_code==409
            fresh=(await c.post(base,json=data)).json()
            await c.post(S+"/"+uid+"/cerrar",json={"version":session["version"]})
            detail=(await other.get("/api/sesiones/"+uid)).json()
            assert detail["cita_id"] == booking["id"] and detail["paciente_id"] == p and detail["fin"]
            assert detail["evaluaciones"][0]["id"] == data["evaluacion_id"]
            attempts=detail["evaluaciones"][0]["intentos"]
            assert attempts[-1]["articulacion"]=="Hombro" and attempts[-1]["movimiento"]=="abduccion_hombro"
            assert [x["estado"] for x in attempts] == ["fallido","fallido","confirmado","descartado","confirmado"]
            assert [x["repeticion"] for x in attempts] == [1,1,1,2,2]
            assert attempts[0]["incidencias"] == {"video_invalido":1}
            assert attempts[1]["incidencias"] == {"sin_persona":4}
            assert attempts[2]["motivo"] == "encuadre" and attempts[2]["numero"] == 3
            assert attempts[-1]["angulo"] == frame["angulo"] and attempts[-1]["tiempo_ms"] == 100
            assert attempts[-1]["confirmado_por"] and attempts[-1]["lado"]=="I"
            assert all(x["angulo"] is None for x in attempts if x["estado"]!="confirmado")
            assert (await c.post(confirm, json=choice)).status_code == 409
            assert (await c.post(base,json=data)).status_code==409
            assert (await c.post("/api/capturas/"+fresh["id"]+"/analizar",content=raw,headers=headers)).status_code==409
            # F06. Ninguna ruta de descarga y ningún comprobante o trazado en el historial.
            assert all(set(item).isdisjoint({"cuadros","puntos","comprobante","video","url","archivo"})
                       for item in attempts)
            direct = "/api/capturas/"+grant.json()["id"]+"/video"
            assert (await c.get(direct)).status_code == 404
            old_token = c.cookies[COOKIE]
            assert (await c.post("/api/logout")).status_code == 204
            for revoked in (False,True):
                if revoked:
                    c.cookies.set(COOKIE,old_token)
                assert (await c.get(direct)).status_code == 404
                assert (await c.get("/api/sesiones/"+uid)).status_code == 401
                assert (await c.post(endpoint,content=raw,headers=allow)).status_code == 401
                assert (await c.post(confirm,json=choice)).status_code == 401
            assert (await other.get("/api/sesiones/"+uid)).json()["evaluaciones"][0]["intentos"] == attempts

    asyncio.run(run())


def test_zero_discard_and_concurrent_confirmation(setup, monkeypatch):
    a, _, patient, _, login = setup

    def synthetic(*args, **kwargs):
        return dict(cuadros=[dict(tiempo_ms=t, angulo=0.0) for t in (0, 100)],
                    duracion_ms=200, fotogramas=2, validos=2, incidencias={})

    monkeypatch.setattr("clip.analyze_clip", synthetic)

    async def run():
        async with client() as c:
            await c.post("/api/login", json=login)
            session = (await c.post(S, json=dict(paciente_id=patient, atendio_id=a))).json()
            url = "/api/sesiones/" + session["id"]
            record = (await c.post(url+"/evaluaciones", json=dict(motivo="Control", version=1))).json()
            data = dict(evaluacion_id=record["evaluaciones"][0]["id"], version=record["version"],
                        movimiento="flexion_codo", lado="D", referencia="T-02", modalidad="habitual",
                        consentimiento=True, supervision=True)
            base = "/api/capturas/"
            assert (await c.post(base+"autorizar",json={**data,"repeticion":0})).status_code == 422
            grant = (await c.post(base+"autorizar",json=data)).json()
            path = base+grant["id"]
            async def analyze(query):
                report = (await c.post(path+"/analizar"+query,content=b"x",
                                       headers={"Content-Type":"video/mp4"})).json()
                return dict(intento_id=report["intento_id"],comprobante=report["cuadros"][0]["comprobante"])
            first = await analyze("")
            discarded = await c.post(path+"/descartar",json={"intento_id":first["intento_id"]})
            assert discarded.status_code == 200
            assert (await c.post(path+"/confirmar",json=first)).status_code == 409
            second = await analyze("?motivo=revision")
            # RNF03. Simular un error entre la escritura y la confirmación de la transacción.
            from sqlalchemy import event
            from sqlalchemy.exc import OperationalError
            def interrupt(conn, cursor, statement, parameters, context, executemany):
                if "UPDATE intento SET estado='confirmado'" in statement:
                    raise OperationalError("interrupción simulada", {}, Exception())
            event.listen(engine, "after_cursor_execute", interrupt)
            try:
                assert (await c.post(path+"/confirmar",json=second)).status_code == 503
            finally:
                event.remove(engine, "after_cursor_execute", interrupt)
            pending = (await c.get(url)).json()["evaluaciones"][0]["intentos"][1]
            assert pending["estado"] == "revisable" and pending["angulo"] is None
            results = await asyncio.gather(*(c.post(path+"/confirmar",json=second) for _ in range(2)))
            assert sorted(r.status_code for r in results) == [200,409]
            attempts = (await c.get(url)).json()["evaluaciones"][0]["intentos"]
            assert [i["angulo"] for i in attempts] == [None,0]
            assert attempts[1]["cuadro"] == attempts[1]["tiempo_ms"] == 0

    asyncio.run(run())


def test_missing_landmark_then_retry(setup, monkeypatch):
    a, _, patient, _, login = setup
    body = example()
    body[16].visibility = 0.1
    observations = iter([sample([body]),sample([example()])])

    def synthetic(*args, **kwargs):
        frame = overlay_frame(next(observations), "flexion_codo", "D")
        issue = frame["incidencia"]
        return dict(cuadros=[frame,dict(frame,tiempo_ms=100)], duracion_ms=200, fotogramas=2,
                    validos=0 if issue else 2, incidencias={issue:2} if issue else {})

    monkeypatch.setattr("clip.analyze_clip", synthetic)

    async def run():
        async with client() as c:
            await c.post("/api/login", json=login)
            session = (await c.post(S, json=dict(paciente_id=patient, atendio_id=a))).json()
            url = "/api/sesiones/" + session["id"]
            record = (await c.post(url+"/evaluaciones", json=dict(motivo="Control", version=1))).json()
            data = dict(evaluacion_id=record["evaluaciones"][0]["id"], version=record["version"],
                        movimiento="flexion_codo", lado="D", referencia="T-03", modalidad="habitual",
                        consentimiento=True, supervision=True)
            grant = (await c.post("/api/capturas/autorizar",json=data)).json()
            path = "/api/capturas/"+grant["id"]+"/analizar"
            video_data = dict(content=b"x",headers={"Content-Type":"video/mp4"})
            failed = (await c.post(path,**video_data)).json()
            assert "comprobante" not in failed["cuadros"][0]
            retry = (await c.post(path+"?motivo=seguimiento",**video_data)).json()
            assert retry["numero"]==2 and retry["validos"]==2
            first, second = (await c.get(url)).json()["evaluaciones"][0]["intentos"]
            assert first["medicion_id"]==second["medicion_id"]
            assert first["angulo"] is None and first["incidencias"]=={"confianza_insuficiente":2}
            assert second["estado"]=="revisable" and second["angulo"] is None
    asyncio.run(run())
