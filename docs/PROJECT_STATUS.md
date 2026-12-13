# Estado al 13 de diciembre de 2026

**Fase 6.1 implementada. Siguiente incremento: fase 6.2, integración de MediaPipe por fotograma.**

AppKiretra 0.6.1. PostgreSQL en 55432 con Alembic 0006 y FastAPI en 8000. [Inicio local](../README.md), [fase 6.1](sprints/sprint-06-1.md) y [cálculo 2D](computer-vision/angular-calculation.md).

- La geometría y las guías animadas ya funcionan con puntos sintéticos. Los GIF se consultan desde Inicio y desde evaluaciones. Los ángulos de ejemplo no se guardan. No hay carga de videos ni captura de cámara en la interfaz todavía.
- En 6.2 partir de backend/vision_check.py y backend/angles.py. Mapear los puntos anatómicos, mantener el tiempo de cada cuadro, corregir orientación y validar presencia y visibilidad reales. No sustituir calidad faltante por los valores del ejemplo. Conservar las incidencias sin convertirlas en cero.
- La migración 0007 queda disponible para la persistencia de mediciones cuando se implemente. Conservar evaluacion.id, sesión abierta, lado, repetición e intentos. Separar captura, visualización, selección y persistencia según el roadmap.
- Trabajar con datos ficticios. El piloto requiere consentimiento y contraste profesional. No almacenar videos en el repositorio ni en OneDrive. Desactivar demo antes de usar datos reales.
- Ejecutar ./.venv/Scripts/python -m pytest backend -q, npm.cmd --prefix frontend run build y npm.cmd --prefix frontend test. Reiniciar la API tras cambios de Python. Actualizar el sprint y verificar el SHA remoto al publicar.
