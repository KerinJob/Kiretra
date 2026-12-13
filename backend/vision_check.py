"""Preparación explícita y verificación local de Pose Landmarker."""
import argparse
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

import cv2
import numpy as np

from local_db import HOME
from pose import MODEL, SHA, URL, VisionError, detector, observe

SAMPLE = HOME / "sample.jpg"
SAMPLE_URL = "https://storage.googleapis.com/mediapipe-assets/pose.jpg"
SAMPLE_SHA = "c8a830ed683c0276d713dd5aeda28f415f10cd6291972084a40d0d8b934ed62b"


def prepare(path: Path, url: str, expected: str):
    HOME.mkdir(exist_ok=True)
    if not path.exists():
        with urlopen(url, timeout=60) as source:
            data = source.read()
        if sha256(data).hexdigest() != expected:
            raise VisionError("descarga_invalida")
        path.write_bytes(data)
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise VisionError("archivo_local_invalido")


def sample_image():
    if not SAMPLE.is_file():
        raise VisionError("ejemplo_ausente")
    data = SAMPLE.read_bytes()
    if sha256(data).hexdigest() != SAMPLE_SHA:
        raise VisionError("ejemplo_invalido")
    return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)


def check(photo: Path | None = None):
    prepare(MODEL, URL, SHA)
    with detector() as model:
        images = [np.zeros((480, 640, 3), dtype=np.uint8) for _ in range(2)]
        if photo:
            images.append(cv2.imread(str(photo)))
        for i, image in enumerate(images):
            if image is None:
                raise VisionError("imagen_ilegible")
            frame = observe(model, image, i, i*100, i*100, "prueba")
            print(f"{frame.timestamp_ms} ms: {frame.landmark_count} puntos")
            if frame.pose_count != (1 if i == 2 else 0) or frame.landmark_count != (33 if i == 2 else 0):
                raise VisionError("deteccion_inesperada")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("imagen", nargs="?", type=Path)
    parser.add_argument("--preparar-ejemplo", action="store_true")
    args = parser.parse_args()
    if args.preparar_ejemplo:
        prepare(SAMPLE, SAMPLE_URL, SAMPLE_SHA)
    check(SAMPLE if args.preparar_ejemplo else args.imagen)
