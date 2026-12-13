"""Adaptador local de Pose Landmarker para una secuencia, sin persistencia."""
from dataclasses import dataclass
from hashlib import sha256
from math import isfinite

import cv2
import mediapipe as mp
import numpy as np

from angles import POINTS, Movement, Point, Result, Side, measure
from local_db import HOME

MODEL = HOME / "pose.task"
URL = ("https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
       "pose_landmarker_lite/float16/1/pose_landmarker_lite.task")
SHA = "59929e1d1ee95287735ddd833b19cf4ac46d29bc7afddbbf6753c459690d574a"
# Lado anatómico de la persona, no posición en pantalla.
INDICES = {
    "hombro_I": 11, "hombro_D": 12, "codo_I": 13, "codo_D": 14,
    "muneca_I": 15, "muneca_D": 16, "cadera_I": 23, "cadera_D": 24,
}


class VisionError(Exception):
    """Incidencia técnica sin rutas, datos personales ni imágenes."""


@dataclass(frozen=True)
class Observation:
    index: int
    timestamp_ms: int
    source_ms: float | None
    timing: str
    width: int
    height: int
    pose_count: int
    landmark_count: int
    points: dict[str, Point]
    missing: dict[str, str]

    def angle(self, movement: Movement, side: Side) -> Result:
        if not self.pose_count:
            return Result(issue="sin_persona")
        if self.pose_count != 1:
            return Result(issue="varias_personas")
        for joint in POINTS[movement]:
            key = f"{joint}_{side}"
            if key in self.missing:
                return Result(issue=self.missing[key], point=key)
        return measure(movement, side, self.points, self.width, self.height, "normalizadas")


def detector():
    """Cada clip usa un detector independiente y su propio reloj."""
    if not MODEL.is_file():
        raise VisionError("modelo_ausente")
    data = MODEL.read_bytes()
    if sha256(data).hexdigest() != SHA:
        raise VisionError("modelo_invalido")
    vision = mp.tasks.vision
    return vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_buffer=data),
        running_mode=vision.RunningMode.VIDEO, num_poses=2,
    ))


def extract(poses):
    points, missing = {}, {}
    if len(poses) != 1:
        return points, missing
    for name, index in INDICES.items():
        if index >= len(poses[0]) or poses[0][index] is None:
            missing[name] = "punto_ausente"
            continue
        landmark = poses[0][index]
        coords = [getattr(landmark, attr, None) for attr in ("x", "y")]
        quality = [getattr(landmark, attr, None) for attr in ("visibility", "presence")]
        if any(v is None or not isfinite(v) for v in coords):
            missing[name] = "coordenada_invalida"
        elif any(v is None or not isfinite(v) or not 0 <= v <= 1 for v in quality):
            missing[name] = "calidad_no_disponible"
        else:
            points[name] = Point(*coords, *quality)
    return points, missing


def observe(model, bgr: np.ndarray, index: int, timestamp_ms: int,
            source_ms: float | None, timing: str) -> Observation:
    if bgr.ndim != 3 or bgr.shape[2] != 3 or bgr.dtype != np.uint8 or not bgr.size:
        raise VisionError("fotograma_invalido")
    height, width = bgr.shape[:2]
    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    poses = model.detect_for_video(image, timestamp_ms).pose_landmarks
    points, missing = extract(poses)
    return Observation(index, timestamp_ms, source_ms, timing, width, height,
                       len(poses), len(poses[0]) if len(poses) == 1 else 0, points, missing)
