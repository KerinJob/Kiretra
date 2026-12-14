"""Decodificación acotada de un clip recibido en memoria, sin rutas del cliente."""
from contextlib import nullcontext
from collections import Counter
from io import BytesIO
from math import isfinite
from threading import Event
from time import monotonic

import av
import cv2

from angles import POINTS, Movement, Side
from pose import Observation, detector, observe
from video_frames import orient

MAX_BYTES = 40 * 1024 * 1024
MAX_MS = 30000
MAX_FRAMES = 1800


class InvalidClip(ValueError):
    pass


def container_type(data: BytesIO, mime: str):
    prefix = data.read(128)
    data.seek(0)
    if mime == "video/webm" and prefix.startswith(b"\x1a\x45\xdf\xa3") and b"webm" in prefix:
        return "matroska", {"vp8", "vp9"}
    if mime == "video/mp4" and prefix[4:8] == b"ftyp" and prefix[8:12] in {
        b"isom", b"iso2", b"iso4", b"iso5", b"iso6", b"mp41", b"mp42", b"avc1", b"M4V ",
    }:
        return "mov", {"h264"}
    raise InvalidClip("El contenido no coincide con un archivo MP4 o WebM compatible.")


def check_size(w: int, h: int):
    if min(w, h) < 120 or min(w, h) > 1080 or max(w, h) > 1920:
        raise InvalidClip("Usa una resolución de hasta 1920 × 1080, horizontal o vertical.")


def overlay_frame(sample: Observation, movement: Movement, side: Side):
    """Devolver solo referencias 2D válidas del lado solicitado, en orden A, B, C."""
    reading = sample.angle(movement, side)
    quality = None
    coordinates = None
    if reading.angle is not None:
        quality = 1.0
        coordinates = []
        for joint in POINTS[movement]:
            p = sample.points[f"{joint}_{side}"]
            quality = min(quality, p.visibility, p.presence)
            coordinates.append([p.x, p.y])
    return {"tiempo_ms": sample.timestamp_ms, "angulo": reading.angle,
            "calidad": quality, "puntos": coordinates, "incidencia": reading.issue}


def analyze_clip(data: BytesIO, mime: str, movement: Movement, side: Side,
                 rotation: int, mirrored: bool, cancel: Event, *, include_frames: bool = False, inspect_only: bool = False):
    fmt, codecs = container_type(data, mime)
    began = monotonic()
    try:
        with av.open(data, mode="r", format=fmt, options={"protocol_whitelist": "pipe"}) as source:
            if len(source.streams.video) != 1:
                raise InvalidClip("El archivo debe contener una única pista de video.")
            stream = source.streams.video[0]
            if stream.codec_context.name not in codecs:
                raise InvalidClip("Usa MP4 con H.264 o WebM con VP8 o VP9.")
            check_size(stream.width, stream.height)
            declared = float(stream.duration * stream.time_base) if stream.duration else None
            if declared and declared > MAX_MS / 1000 + 0.05:
                raise InvalidClip("El video excede los 30 segundos.")
            stream.codec_context.options = {"err_detect": "explode", "max_pixels": "2073600"}
            first = last = None
            times = []
            samples = []
            issues = Counter()
            shape = None
            duration = 0
            with (nullcontext() if inspect_only else detector()) as model:
                for index, frame in enumerate(source.decode(stream)):
                    if cancel.is_set() or monotonic() - began > 120:
                        raise InvalidClip("Se interrumpió el análisis. Prueba con una toma más corta.")
                    if index >= MAX_FRAMES:
                        raise InvalidClip("El video excede los 1800 fotogramas.")
                    if frame.is_corrupt or frame.pts is None or not frame.time_base:
                        raise InvalidClip("Fotograma dañado o sin tiempo de presentación.")
                    check_size(frame.width, frame.height)
                    stamp = float(frame.pts * frame.time_base * 1000)
                    if not isfinite(stamp) or (last is not None and stamp <= last):
                        raise InvalidClip("El video contiene tiempos inválidos.")
                    if first is None:
                        first = stamp
                    last = stamp
                    ms = round(stamp - first)
                    duration = ms + max(0, round((frame.duration or 0) * frame.time_base * 1000))
                    if ms >= MAX_MS or duration > MAX_MS + 50:
                        raise InvalidClip("El video excede los 30 segundos.")
                    if times and ms <= times[-1]:
                        raise InvalidClip("Los fotogramas tienen tiempos demasiado cercanos.")
                    times.append(ms)
                    # PyAV informa giro antihorario. El control manual es horario.
                    turn = (rotation - frame.rotation) % 360
                    if turn not in (0, 90, 180, 270):
                        raise InvalidClip("Orientación no compatible.")
                    if inspect_only:
                        if shape and shape != (frame.height,frame.width):
                            raise InvalidClip("La resolución cambia durante la toma.")
                        shape = (frame.height,frame.width)
                        continue
                    image = orient(frame.to_ndarray(format="bgr24"), turn, mirrored)
                    if shape and image.shape != shape:
                        raise InvalidClip("La resolución cambia durante la toma.")
                    shape = image.shape
                    sample = observe(model, image, index, ms, stamp, "video")
                    info = overlay_frame(sample, movement, side)
                    if info["incidencia"]:
                        issues[info["incidencia"]] += 1
                    if include_frames:
                        samples.append(info)
            if not shape or len(times) < 2:
                raise InvalidClip("No se pudieron leer al menos dos fotogramas.")
            if stream.frames and len(times) != stream.frames:
                raise InvalidClip("Faltan fotogramas. Intenta con el archivo original.")
            if duration == times[-1]:
                duration += times[-1] - times[-2]
            if duration > MAX_MS + 50:
                raise InvalidClip("El video excede los 30 segundos.")
            if declared and duration + 250 < declared * 1000:
                raise InvalidClip("El video terminó antes de lo previsto.")
            report = {"fotogramas": len(times), "validos": len(times)-sum(issues.values()),
                    "duracion_ms": duration, "ancho": shape[1], "alto": shape[0],
                    "incidencias": dict(issues), "procesamiento_ms": round((monotonic()-began)*1000)}
            if include_frames:
                report.update(cuadros=samples, movimiento=movement, lado=side,
                              referencias=list(POINTS[movement]))
            return report
    except (av.FFmpegError, cv2.error, OverflowError, ZeroDivisionError) as exc:
        raise InvalidClip("No se pudo decodificar el video. Revisa el formato o repite la toma.") from exc
