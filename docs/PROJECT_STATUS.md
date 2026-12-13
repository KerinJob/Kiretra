# Estado al 13 de diciembre de 2026

**Fase 5 implementada. Siguiente incremento: fase 6, medición por video.**

AppKiretra 0.5.0. PostgreSQL aislado en 55432 con Alembic 0006 y FastAPI en 8000. [Inicio local](../README.md) y [guía de sesiones](sprints/sprint-05.md).

- Las sesiones se inician desde Agenda. La ficha admite observaciones generales y múltiples evaluaciones con autor y último editor. Las sesiones cerradas son de consulta. El directorio y el historial del paciente comparten el componente SessionHistory.
- Para la fase 6 revisar RF06–RF08, RF10–RF11, RN04 y RN06, el protocolo de captura y las pruebas U-01 a U-05, F05, I-01 e I-02. Partir de evaluacion.id y del catálogo movimiento. Aplicar migración 0007. La inferencia aislada de la fase 1 no acredita precisión angular.
- Mantener el vínculo evaluación → sesión → paciente y validar que la sesión esté abierta antes de confirmar una medición. Probar geometría y lecturas inválidas con datos sintéticos antes de grabar. Modelo y videos fuera del repositorio y OneDrive.
- Sigue pendiente contrastar ficha, convenciones angulares, condiciones de captura y política de horarios con Kinesport. Usar datos ficticios, desactivar demo antes de datos reales.
- Ejecutar ./.venv/Scripts/python -m pytest backend -q, npm.cmd --prefix frontend run build y npm.cmd --prefix frontend test. Reiniciar la API al cambiar Python. Mantener actualizado el sprint y verificar el SHA publicado.
