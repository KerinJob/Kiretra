"""Análisis secuencial de archivos de prueba locales con OpenCV y MediaPipe."""
from contextlib import closing
from math import isfinite
from pathlib import Path
from typing import Iterator

import cv2
import numpy as np

from pose import Observation, VisionError, detector, observe


def frame_time(raw: float, previous: int, fps: float) -> tuple[int, float | None, str]:
    """Conservar el tiempo original y distinguir todo ajuste del reloj del modelo."""
    source = raw if isfinite(raw) and raw >= 0 else None
    if source is not None and round(source) > previous:
        return round(source), source, "video"
    if previous < 0:
        return 0, source, "origen_estimado"
    if not isfinite(fps) or fps <= 0:
        raise VisionError("tiempo_no_disponible")
    return previous + max(1, round(1000 / fps)), source, "estimado_fps"


def orient(frame: np.ndarray, rotation: int, mirrored: bool):
    """Giro adicional horario tras aplicar los metadatos. Deshacer espejo al final."""
    if rotation not in (0, 90, 180, 270):
        raise VisionError("orientacion_invalida")
    if rotation:
        frame = np.rot90(frame, -(rotation // 90))
    if mirrored:
        frame = frame[:, ::-1]
    return np.ascontiguousarray(frame)


def analyze_file(path: Path, *, rotation: int = 0, mirrored: bool = False) -> Iterator[Observation]:
    """Recibe una ruta local confiable, nunca una URL ni un índice de cámara."""
    if not path.is_file():
        raise VisionError("archivo_ausente")
    capture = cv2.VideoCapture(str(path.resolve()), cv2.CAP_FFMPEG)
    try:
        if not capture.isOpened():
            raise VisionError("video_ilegible")
        capture.set(cv2.CAP_PROP_ORIENTATION_AUTO, 1)
        if capture.get(cv2.CAP_PROP_ORIENTATION_META) and not capture.get(cv2.CAP_PROP_ORIENTATION_AUTO):
            raise VisionError("orientacion_no_aplicada")
        fps = capture.get(cv2.CAP_PROP_FPS)
        previous = -1
        index = 0
        with detector() as model:
            while True:
                ok, frame = capture.read()
                if not ok:
                    if index == 0:
                        raise VisionError("video_sin_fotogramas")
                    break
                now, raw, timing = frame_time(capture.get(cv2.CAP_PROP_POS_MSEC), previous, fps)
                previous = now
                yield observe(model, orient(frame, rotation, mirrored), index, now, raw, timing)
                index += 1
    finally:
        capture.release()


if __name__ == "__main__":
    import argparse
    import json
    from dataclasses import asdict
    from angles import POINTS

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path)
    parser.add_argument("movimiento", choices=POINTS)
    parser.add_argument("lado", choices=["D", "I"])
    parser.add_argument("--giro", type=int, choices=[0, 90, 180, 270], default=0)
    parser.add_argument("--espejo", action="store_true")
    args = parser.parse_args()
    try:
        with closing(analyze_file(args.archivo, rotation=args.giro, mirrored=args.espejo)) as stream:
            for sample in stream:
                print(json.dumps({**asdict(sample), "movement": args.movimiento, "side": args.lado,
                                  "result": asdict(sample.angle(args.movimiento, args.lado))},
                                 allow_nan=False))
    except VisionError as exc:
        parser.error(str(exc))
