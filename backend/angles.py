"""Geometría 2D independiente de cámara, inferencia y almacenamiento."""
from dataclasses import dataclass
from math import acos, degrees, hypot, isfinite
from typing import Literal, Mapping

Movement = Literal["flexion_codo", "abduccion_hombro"]
Side = Literal["D", "I"]
Space = Literal["pixeles", "normalizadas"]
POINTS = {
    "flexion_codo": ("hombro", "codo", "muneca"),
    "abduccion_hombro": ("cadera", "hombro", "codo"),
}
ALGORITHM = "2d-1.0"


@dataclass(frozen=True)
class Point:
    x: float
    y: float
    visibility: float = 1.0
    presence: float = 1.0


@dataclass(frozen=True)
class Result:
    geometric: float | None = None
    angle: float | None = None
    issue: str | None = None
    point: str | None = None


def geometric_angle(a: Point | None, b: Point | None, c: Point | None,
                    min_length: float = 1e-8) -> Result:
    """Ángulo ABC en grados, con el vértice en B y unidades de imagen isotrópicas."""
    if a is None or b is None or c is None:
        return Result(issue="punto_ausente")
    if not all(isfinite(v) for p in (a, b, c) for v in (p.x, p.y)):
        return Result(issue="coordenada_invalida")
    ux, uy = a.x - b.x, a.y - b.y
    vx, vy = c.x - b.x, c.y - b.y
    u, v = hypot(ux, uy), hypot(vx, vy)
    if not isfinite(u) or not isfinite(v):
        return Result(issue="coordenada_invalida")
    if min(u, v) <= max(0, min_length):
        return Result(issue="segmento_degenerado")
    cosine = (ux / u) * (vx / v) + (uy / u) * (vy / v)
    return Result(geometric=degrees(acos(max(-1.0, min(1.0, cosine)))))


def measure(movement: Movement, side: Side, points: Mapping[str, Point],
            width: int, height: int, space: Space = "pixeles",
            confidence: float = 0.7, min_pixels: float = 1.0) -> Result:
    """Selecciona solo el lado anatómico pedido. Los umbrales son provisionales."""
    if movement not in POINTS or side not in ("D", "I"):
        raise ValueError("Movimiento o lado desconocido")
    if space not in ("pixeles", "normalizadas") or width <= 0 or height <= 0:
        raise ValueError("Sistema de coordenadas inválido")
    if not 0 <= confidence <= 1 or not isfinite(min_pixels) or min_pixels < 0:
        raise ValueError("Umbral inválido")
    selected = []
    for joint in POINTS[movement]:
        name = f"{joint}_{side}"
        p = points.get(name)
        if p is None:
            return Result(issue="punto_ausente", point=name)
        if not all(isfinite(t) and confidence <= t <= 1 for t in (p.visibility, p.presence)):
            return Result(issue="confianza_insuficiente", point=name)
        x, y = (p.x * width, p.y * height) if space == "normalizadas" else (p.x, p.y)
        if not (isfinite(x) and isfinite(y)):
            return Result(issue="coordenada_invalida", point=name)
        if not (0 <= x <= width and 0 <= y <= height):
            return Result(issue="fuera_de_cuadro", point=name)
        selected.append(Point(x, y))
    result = geometric_angle(*selected, min_length=min_pixels)
    if result.geometric is None:
        return result
    value = 180 - result.geometric if movement == "flexion_codo" else result.geometric
    return Result(geometric=result.geometric, angle=value)
