from uuid import uuid4

from selection import prepare, read_ticket, windows


def frames(*angles):
    return [dict(tiempo_ms=i*100, angulo=a) for i, a in enumerate((0, 0, 0, 0, *angles))]


def test_median_is_real_and_ties_use_earliest():
    assert windows(frames(80, 82, 81, 82, 81, 83)) == [
        dict(inicio=4, fin=9, cuadro=5, variacion=3)]
    assert [w["cuadro"] for w in windows(frames(*[20]*7))] == [4, 5]


def test_ranking_and_return_to_start():
    choices = windows(frames(91, 90, 90, 90, 90, 90, *[60]*6, *[0]*7))
    assert [w["cuadro"] for w in choices] == [10, 5]


def test_short_unstable_missing_or_discontinuous():
    assert not windows(frames(*[50]*5))
    assert not windows(frames(30, 30, 34, 30, 30, 30))
    assert not windows(frames(30, 30, None, 30, 30, 30))
    assert not windows(frames(*[4]*10))
    data = frames(*[50]*6)
    data[-1]["tiempo_ms"] += 100
    assert not windows(data)
    data[0]["angulo"] = None
    assert not windows(data + frames(*[50]*7))


def test_signed_zero_bound_to_grant_and_no_ticket_on_error():
    uid = uuid4()
    report = {"cuadros": frames(None)}
    prepare(uid, report)
    ticket = report["cuadros"][0]["comprobante"]
    assert read_ticket(uid, ticket)["angulo"] == 0
    assert read_ticket(uuid4(), ticket) is None
    assert "comprobante" not in report["cuadros"][-1]
