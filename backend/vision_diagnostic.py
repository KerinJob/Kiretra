"""Prueba acotada y reproducible sobre una referencia pública de MediaPipe."""
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
import mediapipe as mp
import numpy as np

from angles import ALGORITHM, POINTS
from local_db import HOME
from pose import SHA, VisionError
from video_frames import analyze_file
from vision_check import sample_image


def write_reference(path: Path):
    image = sample_image()
    if image is None:
        raise VisionError("ejemplo_invalido")
    # MJPEG requiere dimensiones pares. Se agrega una fila sin deformar la muestra.
    height, width = image.shape[:2]
    image = cv2.copyMakeBorder(image, 0, height%2, 0, width%2, cv2.BORDER_REPLICATE)
    writer = cv2.VideoWriter(str(path), cv2.CAP_FFMPEG, cv2.VideoWriter_fourcc(*"MJPG"),
                             10, (image.shape[1], image.shape[0]))
    try:
        if not writer.isOpened():
            raise VisionError("codificador_no_disponible")
        for _ in range(2):
            writer.write(np.zeros_like(image))
        for _ in range(4):
            writer.write(image)
    finally:
        writer.release()


def diagnose():
    HOME.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=HOME, prefix="test-") as directory:
        path = Path(directory) / "reference.avi"
        write_reference(path)
        frames = list(analyze_file(path))
    if len(frames) != 6 or any(f.pose_count for f in frames[:2]):
        raise VisionError("control_negativo_fallido")
    if any(f.pose_count != 1 or f.landmark_count != 33 for f in frames[2:]):
        raise VisionError("control_positivo_fallido")
    summary = []
    for f in frames:
        readings = []
        for movement in POINTS:
            for side in ("D", "I"):
                result = f.angle(movement, side)
                readings.append({"movimiento": movement, "lado": side,
                                 "angulo": result.angle, "incidencia": result.issue})
        summary.append({"indice": f.index, "tiempo_ms": f.timestamp_ms, "reloj": f.timing,
                        "puntos": f.landmark_count, "lecturas": readings})
    return {"mediapipe": mp.__version__, "opencv": cv2.__version__, "modelo_sha256": SHA,
            "algoritmo": ALGORITHM, "fotogramas": summary}


if __name__ == "__main__":
    import json
    print(json.dumps(diagnose(), ensure_ascii=False, allow_nan=False))
