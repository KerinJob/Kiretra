# Estado al 13 de diciembre de 2026

**Fase 6.5 implementada. Sigue la fase 6.6 con el registro de mediciones, intentos e incidencias.**

AppKiretra 0.6.5. PostgreSQL aislado en 55432 con Alembic 0008 y FastAPI en 8000. [Inicio local](../README.md), [sprint 6.5](sprints/sprint-06-5.md) y [selección de fotograma](computer-vision/frame-selection.md).

- Desde una evaluación abierta se autoriza el uso habitual o piloto y se graba o importa una toma. Tras el análisis, el visor muestra puntos, segmentos, arco y grados en función de los tiempos relativos. Para piloto, confirmar la referencia anotada externamente antes del análisis. No se han persistido ángulos ni videos.
- En 6.5 se propone un cuadro estable y el profesional puede acotar el tramo, revisar y confirmar temporalmente. Para 6.6 partir de backend/selection.py, backend/capture_api.py y frontend/src/FrameSelection.tsx. Vincular cada lectura a un intento único, conservar los reintentos y distinguir confirmación temporal de guardado en la historia.
- La siguiente migración disponible es 0009. Para 6.6 prever mediciones, intentos e incidencias enlazados con evaluacion.id. Probar con cámara física antes del piloto y mantener los datos reales fuera del repositorio.
- Verificar con ./.venv/Scripts/python -m pytest backend -q, npm.cmd --prefix frontend run build y npm.cmd --prefix frontend test. Aplicar migraciones y reiniciar la API con ./Start-Kiretra.ps1, actualizar documentación y verificar el SHA publicado.
