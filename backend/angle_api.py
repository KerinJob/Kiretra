"""Cálculo sin persistencia. Las guías solo emplean coordenadas sintéticas."""
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field

from angles import ALGORITHM, Movement, Point, Side, Space, measure
from auth import require_profile
from guide_motion import frames

router = APIRouter(prefix="/api/angulos", dependencies=[Depends(require_profile)])


class Sample(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    movimiento: Movement
    lado: Side
    ancho: int = Field(gt=0, le=65536)
    alto: int = Field(gt=0, le=65536)
    espacio: Space
    puntos: dict[Annotated[str, Field(pattern=r"^(cadera|hombro|codo|muneca)_[DI]$")], Point]


@router.post("/calcular")
def calculate(sample: Sample):
    result = measure(sample.movimiento, sample.lado, sample.puntos,
                     sample.ancho, sample.alto, sample.espacio)
    return {"algoritmo": ALGORITHM, "geometrico": result.geometric, "angulo": result.angle,
            "incidencia": result.issue, "punto": result.point}


@router.get("/guia/{movement}")
def guide(movement: Movement):
    return [{"angulo": result.angle, "geometrico": result.geometric, "duracion": delay}
            for _, result, delay in frames(movement)]
