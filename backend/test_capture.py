import asyncio
from io import BytesIO
from threading import Event
from uuid import uuid4

import av
import numpy as np
import pytest
from sqlalchemy import text

from clip import MAX_BYTES, InvalidClip, analyze_clip
from test_agenda import setup, client, engine, S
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
            uid=(await c.post(S,json=dict(paciente_id=p,atendio_id=a))).json()["id"]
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
            with engine.begin() as db:
                db.execute(text("UPDATE autorizacion_captura SET expira=now() WHERE id=:id"),
                           {"id":auth.json()["id"]})
            assert (await c.post(url,content=raw,headers=headers)).status_code==409
            fresh=(await c.post(base,json=data)).json()
            await c.post(S+"/"+uid+"/cerrar",json={"version":session["version"]})
            assert (await c.post(base,json=data)).status_code==409
            assert (await c.post("/api/capturas/"+fresh["id"]+"/analizar",content=raw,headers=headers)).status_code==409

    asyncio.run(run())
