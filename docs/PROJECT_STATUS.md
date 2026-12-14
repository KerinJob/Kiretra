# Estado al 13 de diciembre de 2026

**Prototipo 0.9.0 · Videos por paciente. Validación de campo pendiente.**

AppKiretra 0.9.0. PostgreSQL 17 en 55432 con Alembic 0010. FastAPI en 8000. [Inicio local](../README.md), [informe de pruebas](sprints/sprint-08.md), [manual profesional](manuals/fisioterapeuta.md), [instalación y recuperación](manuals/operacion.md).

- [Videoteca del paciente](sprints/videos-pacientes.md). Se puede subir una copia con autorización de conservación antes de la atención, verla, medirla y retirarla. El respaldo clínico excluye el contenido de video. La captura directa de la evaluación sigue siendo temporal.
- Los incrementos 0 a 7 están implementados. La fase 8 incluye herramientas locales de copia y restauración separada, fichas externas, documentación y ensayos de desarrollo con datos ficticios.
- Próximo paso en el centro según el [procedimiento de campo](testing/campo.md). Verificar el arranque sin Internet y la cámara física, registrar aceptación A-01 y A-02 con tres fisioterapeutas y ejecutar el piloto supervisado con cinco adultos y consentimiento. Verificar retiro de copias externas para completar F06.
- No registrar como ejecutadas las tareas pendientes ni crear resultados simulados para sustituir evidencia real. Mantener datos y archivos de campo fuera de OneDrive y Git. Revisar incidencias y resultados autorizados antes del cierre de la fase.
- Comandos de verificación en el [README](../README.md). Para ensayar RNF07 usar `.venv/Scripts/python -X utf8 backend/backup.py ensayar`. La siguiente migración disponible es 0011.
