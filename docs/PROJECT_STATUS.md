# Estado al 13 de diciembre de 2026

**Fase 6.3 implementada. Próxima tarea: fase 6.4, superposición de puntos, segmentos y ángulos.**

AppKiretra 0.6.3. PostgreSQL aislado en 55432, Alembic 0007, FastAPI en 8000. [Inicio local](../README.md), [sprint 6.3](sprints/sprint-06-3.md) y [contrato de entrada](computer-vision/capture-input.md).

- Desde una evaluación abierta se confirma el consentimiento y se elige movimiento y lado. Se graba sin micrófono o se importa MP4/WebM. La interfaz ofrece vista previa, giro, espejo, análisis y reintento. PostgreSQL conserva la referencia y contexto de autorización. La toma solo existe transitoriamente en Kiretra.
- Para 6.4 partir de backend/clip.py, backend/capture_api.py y frontend/src/Capture.tsx. Conservar los tiempos relativos y aplicar la misma orientación y proporciones a segmentos y video. Devolver únicamente las referencias del movimiento elegido y separar ausencia de datos de 0°. No revelar resultados del piloto antes de registrar la referencia manual.
- La migración 0008 está disponible. La fase 6.5 corresponde a la selección de fotograma y 6.6 a intentos, incidencias e integración con el historial. Las fichas clínicas de desarrollo deben ser ficticias. Probar la cámara del centro antes del piloto.
- Tras actualizar usar ./Start-Kiretra.ps1 -Setup para instalar PyAV y reconstruir la interfaz. Ejecutar ./.venv/Scripts/python -m pytest backend -q, npm.cmd --prefix frontend run build y npm.cmd --prefix frontend test. Actualizar el sprint y comprobar el SHA de GitHub.
