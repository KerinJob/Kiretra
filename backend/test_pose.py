import asyncio
from math import nan
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

import pose
import vision_api
from pose import Observation, VisionError, extract, observe
from test_auth import account, client
from video_frames import analyze_file, frame_time, orient


def landmark(x, y, visibility=1.0, presence=1.0):
    return SimpleNamespace(x=x, y=y, visibility=visibility, presence=presence)


def example():
    body = [None]*33
    body[11] = landmark(.7,.2)
    body[12] = landmark(.3,.2)
    body[13] = landmark(.8,.2)
    body[14] = landmark(.3,.5)
    body[15] = landmark(.9,.2)
    body[16] = landmark(.5,.5)
    body[23] = landmark(.7,.8)
    body[24] = landmark(.3,.8)
    return body


def sample(poses):
    points, issues = extract(poses)
    return Observation(0,0,0,"video",1280,720,len(poses),33,points,issues)


def test_anatomical_indices_both_sides():
    result = sample([example()])
    assert result.angle("flexion_codo","D").angle == 90
    assert result.angle("flexion_codo","I").angle == 0
    assert result.angle("abduccion_hombro","D").angle == 0
    assert result.angle("abduccion_hombro","I").angle == 90


@pytest.mark.parametrize("value,cause", [
    (None, "punto_ausente"), (landmark(nan,.5), "coordenada_invalida"),
    (landmark(.5,.5,None), "calidad_no_disponible"),
    (landmark(.5,.5,1,None), "calidad_no_disponible"),
    (landmark(.5,.5,.69), "confianza_insuficiente"),
    (landmark(.5,.5,1,0), "confianza_insuficiente"),
    (landmark(-.2,.5), "fuera_de_cuadro"),
])
def test_no_assumed_quality_or_side_substitution(value, cause):
    body = example()
    body[16] = value
    frame = sample([body])
    result = frame.angle("flexion_codo","D")
    assert result.angle is None and result.issue == cause and result.point=="muneca_D"
    assert frame.angle("flexion_codo","I").angle == 0
    assert frame.angle("abduccion_hombro","D").angle == 0


def test_reject_absent_and_multiple_people():
    for people,cause in [([], "sin_persona"), ([example(),example()], "varias_personas")]:
        frame = sample(people)
        assert not frame.points
        result = frame.angle("flexion_codo","D")
        assert result.issue == cause and result.angle is None


def test_frame_order_and_fallback():
    last = -1
    output = []
    for value in (0, 41.6, 41.6, 30, nan, 257.2):
        stamp, raw, origin = frame_time(value,last,25)
        assert stamp > last
        output.append((stamp,raw,origin))
        last = stamp
    assert output[1] == (42,41.6,"video")
    assert output[2] == (82,41.6,"estimado_fps")
    assert output[4] == (162,None,"estimado_fps")
    assert output[-1] == (257,257.2,"video")
    with pytest.raises(VisionError,match="tiempo_no_disponible"):
        frame_time(0,0,0)


def test_color_and_orientation():
    data = np.zeros((2,4,3),dtype=np.uint8)
    data[0,0] = [3,8,51]

    def detect(image, timestamp):
        assert timestamp == 73
        assert image.numpy_view()[0,0].tolist()==[51,8,3]
        return SimpleNamespace(pose_landmarks=[example()])

    for angle in [90,180,270]:
        corrected=orient(np.rot90(data,angle//90),angle,False)
        assert np.array_equal(corrected,data)
    frame = observe(SimpleNamespace(detect_for_video=detect),orient(data,90,True),2,73,73,"video")
    assert (frame.width,frame.height)==(2,4)
    with pytest.raises(VisionError):
        orient(data,45,False)


def test_bad_video_and_wrong_model(tmp_path,monkeypatch):
    bad=tmp_path/"broken.avi"
    bad.write_bytes(b"invalid")
    with pytest.raises(VisionError):
        list(analyze_file(bad))
    monkeypatch.setattr(pose, "MODEL", bad)
    with pytest.raises(VisionError,match="modelo_invalido"):
        pose.detector()


def test_real_cpu_clip(account):
    async def run():
        async with client() as c:
            path = "/api/vision/comprobar"
            assert (await c.post(path)).status_code == 401
            await c.post("/api/login",json=account[1])
            with vision_api.busy:
                assert (await c.post(path)).status_code == 429
            response=await c.post(path)
            assert response.status_code == 200, response.text
            frames=response.json()["fotogramas"]
            assert [f["tiempo_ms"] for f in frames]==[0,100,200,300,400,500]
            assert all(f["reloj"]=="video" for f in frames)
            assert [f["puntos"] for f in frames]==[0,0,33,33,33,33]
            for f in frames[:2]:
                assert all(r["angulo"] is None and r["incidencia"]=="sin_persona" for r in f["lecturas"])
            for f in frames[2:]:
                assert len(f["lecturas"])==4
                assert all(0<=r["angulo"]<=180 and r["incidencia"] is None for r in f["lecturas"])
    asyncio.run(run())


def test_motion_and_variable_timing():
    # El GIF verifica que se siga el cambio de postura, no la exactitud clínica.
    path = Path(__file__).resolve().parents[1]/"frontend/public/guias/abduccion_hombro.gif"
    frames = list(analyze_file(path))
    assert len(frames) == 60
    assert [frame.timestamp_ms for frame in frames[:3]] == [0, 850, 900]
    assert all(b.timestamp_ms > a.timestamp_ms for a, b in zip(frames, frames[1:]))
    angles = [frame.angle("abduccion_hombro","D").angle for frame in frames]
    assert angles[30] > angles[0] and angles[30] > angles[-1]
