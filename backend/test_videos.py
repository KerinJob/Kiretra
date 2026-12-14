import asyncio
from io import BytesIO

import av
import pytest
from test_agenda import setup, client, S
from test_capture import video, sample_image
from auth import COOKIE


@pytest.mark.parametrize("codec,mime",[("libx264","video/mp4"),("libvpx","video/webm")])
def test_library(setup,codec,mime):
    owner,_,p,q,login=setup
    path=f"/api/pacientes/{p}/videos"
    url=path+"?movimiento=abduccion_hombro&lado=I"
    headers={"Content-Type":mime,"X-Referencia":"C-123","X-Conservar":"1"}
    raw=video(codec,image=sample_image()[:666])
    async def run():
        async with client() as c:
            assert (await c.get(path)).status_code==401
            await c.post("/api/login",json=login)
            assert (await c.post(url,headers={**headers,"X-Conservar":"0"},content=raw)).status_code==422
            assert (await c.post(url,headers=headers,content=b"bad")).status_code==422
            created=await c.post(url,headers=headers,content=raw)
            assert created.status_code==201,created.text
            vid=created.json()["id"]
            file=path+"/"+vid
            other=f"/api/pacientes/{q}/videos/{vid}"
            assert (await c.get(other)).status_code==404
            assert (await c.delete(other)).status_code==404
            response=await c.get(file)
            assert response.headers["cache-control"]=="no-store"
            with av.open(BytesIO(response.content)) as stream:
                assert len(stream.streams)==1 and len(list(stream.decode(video=0)))==4
            session=(await c.post(S,json=dict(paciente_id=p,atendio_id=owner))).json()
            record=(await c.post("/api/sesiones/"+session["id"]+"/evaluaciones",json=dict(motivo="Test",version=1))).json()
            data=dict(evaluacion_id=record["evaluaciones"][0]["id"],version=record["version"],
                      movimiento="abduccion_hombro",lado="I",referencia="C-123",
                      consentimiento=True,supervision=True,modalidad="habitual")
            grant=(await c.post("/api/capturas/autorizar",json=data)).json()
            base="/api/capturas/"+grant["id"]
            endpoint=base+"/analizar?video_id="+vid
            assert (await c.post(endpoint,headers=headers,content=b"otro")).status_code==409
            trace=(await c.post(endpoint,headers=headers,content=response.content)).json()
            choice=dict(intento_id=trace["intento_id"],comprobante=trace["cuadros"][0]["comprobante"])
            assert (await c.post(base+"/confirmar",json=choice)).status_code==200
            rows=(await c.get(path)).json()
            assert rows[0]["sesion_id"]==session["id"] and rows[0]["angulo"] is not None
            token=c.cookies[COOKIE]
            await c.post("/api/logout")
            c.cookies.set(COOKIE,token)
            assert (await c.get(file)).status_code==401
            c.cookies.clear()
            await c.post("/api/login",json=login)
            assert (await c.delete(file)).status_code==200
            assert (await c.get(file)).status_code==404
            assert (await c.get(path)).json()==[]
            detail=(await c.get("/api/sesiones/"+session["id"])).json()
            assert detail["evaluaciones"][0]["intentos"][0]["angulo"]==rows[0]["angulo"]
    asyncio.run(run())


def test_private_copy_is_silent():
    from videos import silent_copy

    source = BytesIO()
    with av.open(source,mode="w",format="mp4") as out:
        track = out.add_stream("libx264",rate=10)
        track.width,track.height,track.pix_fmt = 320,240,"yuv420p"
        audio = out.add_stream("aac",rate=48000)
        out.metadata["title"]="dato de prueba"
        audio.layout="mono"
        for i in range(4):
            frame = av.VideoFrame(320,240,"yuv420p")
            for plane in frame.planes:
                plane.update(bytes(plane.buffer_size))
            frame.pts=i
            out.mux(track.encode(frame))
            sound = av.AudioFrame(format="fltp",layout="mono",samples=4800)
            sound.sample_rate=48000
            sound.planes[0].update(bytes(sound.planes[0].buffer_size))
            out.mux(audio.encode(sound))
        out.mux(track.encode())
        out.mux(audio.encode())
    source.seek(0)
    with av.open(source) as original:
        assert len(original.streams.audio)==1
    source.seek(0)
    raw, ms = silent_copy(source,"video/mp4","flexion_codo","D")
    with av.open(BytesIO(raw)) as stored:
        assert not stored.streams.audio and ms==400
        assert "title" not in stored.metadata
