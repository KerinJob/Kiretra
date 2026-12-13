import asyncio
from math import inf, nan, sqrt
from pathlib import Path

import pytest
from PIL import Image

from angles import Point, geometric_angle, measure
from guide_motion import frames
from test_auth import account, client

ELBOW = "flexion_codo"
SHOULDER = "abduccion_hombro"


def test_u01_right_angle():
    assert geometric_angle(Point(1, 0), Point(0, 0), Point(0, 1)).geometric == 90


def test_u02_missing_point_never_borrows_opposite_side():
    result = measure(ELBOW, "D", {"hombro_D": Point(5, 0), "codo_D": Point(5, 5),
                                 "muneca_I": Point(9, 5)}, 10, 10)
    assert result.issue == "punto_ausente" and result.point == "muneca_D"
    assert result.angle is None and result.geometric is None


def test_u03_zero_length():
    origin = Point(0, 0)
    assert geometric_angle(origin, origin, Point(1, 1)).issue == "segmento_degenerado"
    assert geometric_angle(Point(1, 1), origin, origin).geometric is None


def test_u04_elbow_convention():
    pts = {"hombro_I": Point(50, 0), "codo_I": Point(50, 50), "muneca_I": Point(50, 100)}
    straight = measure(ELBOW, "I", pts, 100, 100)
    assert straight.angle == 0 and straight.issue is None
    pts["muneca_I"] = Point(50-25*sqrt(3), 25)
    bent = measure(ELBOW, "I", pts, 100, 100)
    assert bent.geometric == pytest.approx(60)
    assert bent.angle == pytest.approx(120)


def test_u05_rectangular_frame():
    pts = {"cadera_D": Point(640, 600), "hombro_D": Point(640, 200), "codo_D": Point(440, 400)}
    normalized = {name: Point(p.x/1280, p.y/720) for name, p in pts.items()}
    pixel = measure(SHOULDER, "D", pts, 1280, 720)
    scaled = measure(SHOULDER, "D", normalized, 1280, 720, "normalizadas")
    assert pixel.angle == pytest.approx(45)
    assert scaled.angle == pytest.approx(pixel.angle)


@pytest.mark.parametrize("side,x", [("I", 90), ("D", 10)])
def test_side_invariance(side, x):
    pts = {"cadera_"+side: Point(50, 90), "hombro_"+side: Point(50, 20), "codo_"+side: Point(x, 20)}
    assert measure(SHOULDER, side, pts, 100, 100).angle == 90


@pytest.mark.parametrize("point,reason", [
    (Point(nan, 1), "coordenada_invalida"), (Point(1, inf), "coordenada_invalida"),
    (Point(2, 20), "fuera_de_cuadro"), (Point(5.1, 5), "segmento_degenerado"),
    (Point(8, 5, 0.6), "confianza_insuficiente"), (Point(8, 5, 1, 0.2), "confianza_insuficiente"),
])
def test_invalid_measurement(point, reason):
    pts = {"hombro_D": Point(5, 0), "codo_D": Point(5, 5), "muneca_D": point}
    result = measure(ELBOW, "D", pts, 10, 10)
    assert result.angle is None and result.issue == reason


@pytest.mark.parametrize("movement,peak", [(ELBOW, 120), (SHOULDER, 90)])
def test_guide_and_math(movement, peak):
    samples = list(frames(movement))
    with Image.open(Path(__file__).resolve().parents[1]/"frontend"/"public"/"guias"/(movement+".gif")) as gif:
        assert gif.n_frames == len(samples) == 60 and gif.info["loop"] == 0
        for i, (_, result, duration) in enumerate(samples):
            gif.seek(i)
            assert gif.info["duration"] == duration
            assert result.angle is not None and 0 <= result.angle <= peak + 1e-8
    assert samples[0][1].angle == 0 and samples[30][1].angle == pytest.approx(peak)


def test_api(account):
    async def check():
        url = "/api/angulos/calcular"
        body = dict(movimiento=ELBOW, lado="D", ancho=100, alto=100, espacio="pixeles",
                    puntos={"hombro_D": {"x": 50, "y": 0}, "codo_D": {"x": 50, "y": 50}})
        async with client() as c:
            assert (await c.post(url,json=body)).status_code == 401
            await c.post("/api/login",json=account[1])
            missing = (await c.post(url,json=body)).json()
            assert missing["angulo"] is None and missing["incidencia"] == "punto_ausente"
            body["puntos"]["muneca_D"] = {"x": 80, "y": 50}
            assert (await c.post(url,json=body)).json()["angulo"] == 90
            for invalid in [dict(lado="X"),dict(ancho=0),dict(movimiento="otro"),dict(espacio="3d")]:
                assert (await c.post(url,json={**body,**invalid})).status_code == 422
            guide = (await c.get("/api/angulos/guia/"+ELBOW)).json()
            assert len(guide)==60 and guide[30]["angulo"] == pytest.approx(120)

    asyncio.run(check())
