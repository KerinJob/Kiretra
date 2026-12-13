"""Run the local detector on synthetic video frames, optionally with a test photo."""
import hashlib
import sys
from urllib.request import urlopen

import cv2
import mediapipe as mp
import numpy as np

from local_db import HOME

MODEL = HOME / "pose.task"
URL = ("https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
       "pose_landmarker_lite/float16/1/pose_landmarker_lite.task")
SHA = "59929e1d1ee95287735ddd833b19cf4ac46d29bc7afddbbf6753c459690d574a"


def check() -> None:
    HOME.mkdir(exist_ok=True)
    if not MODEL.exists():
        with urlopen(URL, timeout=60) as source:
            data = source.read()
        if hashlib.sha256(data).hexdigest() != SHA:
            raise ValueError("Descarga no válida")
        MODEL.write_bytes(data)
    data = MODEL.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Modelo local no válido")
    vision = mp.tasks.vision
    options = vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_buffer=data),
        running_mode=vision.RunningMode.VIDEO,
    )
    with vision.PoseLandmarker.create_from_options(options) as detector:
        frames = [np.zeros((480, 640, 3), dtype=np.uint8) for _ in range(2)]
        if len(sys.argv) > 1:
            frames.append(cv2.imread(sys.argv[1]))
        for i, frame in enumerate(frames):
            image = mp.Image(image_format=mp.ImageFormat.SRGB,
                             data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            poses = detector.detect_for_video(image, i * 100).pose_landmarks
            points = len(poses[0]) if poses else 0
            print(f"{i * 100} ms: {points} puntos")
            if points != (33 if i == 2 else 0):
                raise RuntimeError("Detección inesperada")


if __name__ == "__main__":
    check()
