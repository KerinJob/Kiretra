"""Fichas externas de aceptación y piloto. Sin conexión a PostgreSQL."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from tempfile import mkdtemp

from local_db import HOME

PARTICIPANTS = [f"P-{n:02}" for n in range(1,6)]
MOVEMENTS = ["flexion_codo", "abduccion_hombro"]
PILOT = ["codigo","movimiento","repeticion","intento","lado","goniometro","sistema",
         "misma_posicion","incidencia","fecha","profesional"]
KEYS = [(p,m,str(r)) for p in PARTICIPANTS for m in MOVEMENTS for r in range(1,4)]


def write(path, columns, rows):
    with path.open("x",encoding="utf-8-sig",newline="") as file:
        writer = csv.writer(file,delimiter=";")
        writer.writerow(columns)
        for row in rows:
            writer.writerow([*row, *([""]*(len(columns)-len(row)))])


def templates(folder: Path):
    write(folder/"piloto.csv",PILOT,[(*key,1) for key in KEYS])
    write(folder/"aceptacion.csv",
          ["profesional","tarea","fecha","version","pasos_habituales","fuente","pasos_observados",
           "resultado","dificultades","opinion","motivo_no_ejecucion","evidencia"],
          [(f"F-{n:02}",task) for n in range(1,4) for task in ("A-01","A-02")])
    write(folder/"control.csv",
          ["prueba","fecha","version","entorno","responsable","resultado","estado","evidencia","incidencia"],
          [[case] for case in ("camara_fisica","sin_red","F06","RNF07","instalacion","cierre")])
    write(folder/"retiro.csv",
          ["codigo","referencia_consentimiento","medio","copias","fecha_retiro","responsable","verificacion"],
          [[p] for p in PARTICIPANTS])


def number(value):
    if not value:
        return None
    try:
        n = Decimal(value.replace(",","."))
    except InvalidOperation:
        raise ValueError("Se esperaba un ángulo en grados.") from None
    if not n.is_finite() or not 0 <= n <= 180:
        raise ValueError("Ángulo fuera de 0 a 180 grados.")
    return n


def summarize(path: Path):
    latest = {}
    with path.open(encoding="utf-8-sig",newline="") as file:
        reader = csv.DictReader(file,delimiter=";")
        if reader.fieldnames != PILOT:
            raise ValueError("Conserva la cabecera de piloto.csv y el separador de punto y coma.")
        for line, raw in enumerate(reader,2):
            try:
                if None in raw or None in raw.values():
                    raise ValueError("Cantidad de columnas incorrecta.")
                row = [raw[k].strip() for k in PILOT]
                key = tuple(row[:3])
                if key not in KEYS:
                    raise ValueError("Revisa código, movimiento y repetición.")
                previous = latest.get(key)
                if row[3] != str(1 if not previous else previous[0]+1):
                    raise ValueError("Los intentos deben ser consecutivos por repetición.")
                if previous and previous[1] in ("completo","pendiente"):
                    raise ValueError("Solo se puede reintentar un par fallido o no comparable.")
                if not any(row[4:]):
                    if previous:
                        raise ValueError("Reintento vacío.")
                    latest[key] = (1,"pendiente","","")
                    continue
                side,manual,system,same,issue,date,staff = row[4:]
                if side not in ("D","I") or previous and previous[3] != side:
                    raise ValueError("Indica D o I y mantén el lado al reintentar.")
                if not date or staff not in ("F-01","F-02","F-03"):
                    raise ValueError("Completa fecha y profesional codificado.")
                a,b = number(manual),number(system)
                delta = ""
                if a is None or b is None:
                    state = "sin_ambas" if a is b else "sin_goniometro" if a is None else "sin_sistema"
                elif same == "si":
                    state = "completo"
                    delta = str(abs(a-b)).replace(".",",")
                elif same == "no":
                    state = "no_comparable"
                else:
                    raise ValueError("Indica si o no en misma_posicion.")
                if state != "completo" and not issue:
                    raise ValueError("Falta registrar la incidencia.")
                latest[key] = (int(row[3]),state,delta,side)
            except ValueError as exc:
                raise ValueError(f"Fila {line}. {exc}") from None
    if len(latest) != len(KEYS):
        raise ValueError("Faltan filas de las 30 repeticiones previstas.")
    return [(*key,*latest[key]) for key in KEYS]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resumir",type=Path)
    args = parser.parse_args()
    HOME.mkdir(exist_ok=True)
    if args.resumir:
        try:
            rows = summarize(args.resumir)
        except (ValueError,OSError) as exc:
            parser.error(str(exc))
        folder = Path(mkdtemp(prefix="resultado-",dir=HOME))
        write(folder/"resumen.csv",[*PILOT[:3],"intentos","estado","diferencia_absoluta","lado"],rows)
        print("Pares completos",sum(r[4]=="completo" for r in rows),"de",len(rows))
    else:
        folder = Path(mkdtemp(prefix="validacion-",dir=HOME))
        templates(folder)
    print(folder.resolve())
