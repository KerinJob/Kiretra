"""Trayectorias sintéticas compartidas por el renderizador y la guía local."""
from math import cos, pi, sin

from angles import Movement, Point, measure

WIDTH, HEIGHT = 512, 480
STEPS = 30


def frames(movement: Movement):
    elbow = movement == "flexion_codo"
    for index in [*range(STEPS + 1), *range(STEPS - 1, 0, -1)]:
        travel = (1 - cos(pi * index / STEPS)) / 2
        theta = (120 if elbow else 90) * travel * pi / 180
        if elbow:
            points = {"hombro_D": Point(199, 158), "codo_D": Point(199, 279),
                      "muneca_D": Point(199 + 109*sin(theta), 279 + 109*cos(theta))}
        else:
            points = {"cadera_D": Point(294, 391), "hombro_D": Point(294, 158),
                      "codo_D": Point(294 - 121*sin(theta), 158 + 121*cos(theta))}
        result = measure(movement, "D", points, WIDTH, HEIGHT)
        if result.issue:
            raise ValueError(result.issue)
        delay = 850 if index in (0, STEPS) else 50
        yield points, result, delay
