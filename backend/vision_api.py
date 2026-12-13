"""El diagnóstico no admite archivos, rutas ni entradas clínicas del navegador."""
from threading import Lock

from fastapi import APIRouter, Depends, HTTPException

from auth import require_profile

router = APIRouter(prefix="/api/vision", dependencies=[Depends(require_profile)])
busy = Lock()


@router.post("/comprobar")
def check_vision():
    if not busy.acquire(blocking=False):
        raise HTTPException(429, "Ya se está ejecutando una prueba de visión.")
    try:
        import cv2
        from pose import VisionError
        from vision_diagnostic import diagnose
        try:
            return diagnose()
        except cv2.error:
            raise HTTPException(503, "No se pudo procesar el clip de prueba con OpenCV.") from None
        except VisionError as exc:
            if str(exc) in {"ejemplo_ausente", "modelo_ausente"}:
                raise HTTPException(503, "Faltan archivos de prueba. Ejecuta la instalación con -Setup.") from None
            raise HTTPException(503, f"No se completó la prueba local ({exc}).") from None
    except (ImportError, OSError, RuntimeError, ValueError):
        raise HTTPException(503, "Revisa el entorno local de visión y el modelo instalado.") from None
    finally:
        busy.release()
