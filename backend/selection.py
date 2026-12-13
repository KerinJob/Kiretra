"""Propuestas reproducibles y comprobantes efímeros de cuadros válidos."""
import hmac
from secrets import token_bytes
from statistics import median
from uuid import UUID

_KEY = token_bytes(32)
WINDOW_MS = 500
MAX_GAP_MS = 150
MAX_SPREAD = 3
MIN_CHANGE = 5


def windows(frames):
    """Extremos inclusivos. Cada inicio llega hasta la primera muestra a >= 500 ms."""
    times = [f["tiempo_ms"] for f in frames]
    angles = [f["angulo"] for f in frames]

    def continuous(i):
        return angles[i] is not None and (not i or 0 < times[i] - times[i-1] <= MAX_GAP_MS)

    # No inferir la partida si la toma empieza sin seguimiento o en movimiento.
    baseline = []
    for i, t in enumerate(times):
        if not continuous(i):
            return []
        baseline.append(angles[i])
        if t >= 250:
            break
    if not baseline or max(baseline) - min(baseline) > MAX_SPREAD:
        return []
    initial = median(baseline)
    ranked = []
    first = 0
    for i, angle in enumerate(angles):
        if not continuous(i):
            first = i
        if angle is None or abs(angle - initial) < MIN_CHANGE:
            first = i + 1
            continue
        while first <= i and times[i] - times[first] >= WINDOW_MS:
            segment = angles[first:i+1]
            spread = max(segment) - min(segment)
            if spread <= MAX_SPREAD:
                center = median(segment)
                chosen = min(range(first, i+1), key=lambda k: abs(angles[k] - center))
                ranked.append(dict(inicio=first, fin=i, cuadro=chosen, variacion=spread))
            first += 1
    return sorted(ranked, key=lambda w: w["variacion"])


def prepare(uid: UUID, report: dict):
    frames = report["cuadros"]
    report["ventanas"] = windows(frames)
    for i, frame in enumerate(frames):
        if frame["angulo"] is not None:
            data = f'{i}:{frame["tiempo_ms"]}:{frame["angulo"]}'
            frame["comprobante"] = data + ":" + _sign(uid, data)


def _sign(uid, data):
    return hmac.digest(_KEY, f"{uid}:{data}".encode(), "sha256").hex()


def read_ticket(uid: UUID, ticket: str):
    data, _, signature = ticket.rpartition(":")
    if not hmac.compare_digest(signature.encode(), _sign(uid, data).encode()):
        return None
    index, time, angle = data.split(":")
    return dict(cuadro=int(index), tiempo_ms=int(time), angulo=float(angle))
