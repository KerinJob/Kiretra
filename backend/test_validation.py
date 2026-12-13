import csv
import pytest

from validation import PILOT, summarize, templates, write


def test_external_forms(tmp_path):
    templates(tmp_path)
    assert len((tmp_path/"aceptacion.csv").read_text(encoding="utf-8-sig").splitlines()) == 7
    path = tmp_path/"piloto.csv"
    assert len(summarize(path)) == 30
    assert all(r[4]=="pendiente" for r in summarize(path))
    with path.open(encoding="utf-8-sig",newline="") as file:
        rows = list(csv.reader(file,delimiter=";"))[1:]
    def observation(a,b,same="",issue="falta"):
        return ["I",a,b,same,issue,"2026-12-13","F-01"]
    rows[0][4:] = observation("0","")
    rows[1][4:] = observation("","0")
    rows[2][4:] = observation("","")
    rows[3][4:] = observation("20","30","no")
    rows[4][4:] = observation("0","0","si","")
    rows.append([*rows[0][:3],"2",*observation("1,1","3.5","si","")])
    write(tmp_path/"filled.csv",PILOT,rows)
    summary = summarize(tmp_path/"filled.csv")
    assert summary[0][3:] == (2,"completo","2,4","I")
    assert [r[4] for r in summary[1:5]] == ["sin_goniometro","sin_ambas","no_comparable","completo"]
    assert [r[5] for r in summary[1:5]] == ["","","","0"]
    for index,bad in [(3,"1"),(4,"D"),(5,"NaN"),(6,"181"),(7,"")]:
        updated = rows[-1].copy()
        updated[index] = bad
        invalid = tmp_path/f"bad{index}.csv"
        write(invalid,PILOT,[*rows[:-1],updated])
        with pytest.raises(ValueError):
            summarize(invalid)
