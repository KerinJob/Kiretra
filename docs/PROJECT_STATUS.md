# Estado al 13 de diciembre de 2026

**Fase 6.4 implementada. Siguiente incremento: fase 6.5, propuesta y revisión de fotograma.**

AppKiretra 0.6.4. PostgreSQL aislado en 55432 con Alembic 0008 y FastAPI en 8000. [Inicio local](../README.md), [sprint 6.4](sprints/sprint-06-4.md) y [visor de video](computer-vision/video-overlay.md).

- Desde una evaluación abierta se autoriza el uso habitual o piloto y se graba o importa una toma. Tras el análisis, el visor muestra puntos, segmentos, arco y grados en función de los tiempos relativos. Para piloto, confirmar la referencia anotada externamente antes del análisis. No se han persistido ángulos ni videos.
- En 6.5 partir de backend/clip.py y frontend/src/VideoOverlay.tsx. Ver el [protocolo](computer-vision/capture-protocol.md). Delimitar posición objetivo, evaluar ventanas estables y permitir revisión manual sin elegir cuadros inválidos. No asumir automáticamente el máximo ni el último cuadro. Mantener el lado, el movimiento, el instante y las incidencias.
- La siguiente migración disponible es 0009. Para 6.6 prever mediciones, intentos e incidencias enlazados con evaluacion.id. Probar con cámara física antes del piloto y mantener los datos reales fuera del repositorio.
- Verificar con ./.venv/Scripts/python -m pytest backend -q, npm.cmd --prefix frontend run build y npm.cmd --prefix frontend test. Aplicar migraciones y reiniciar la API con ./Start-Kiretra.ps1, actualizar documentación y verificar el SHA publicado.
