# Estado al 13 de diciembre de 2026

**Fase 4 implementada. Siguiente incremento: fase 5, sesiones y evaluaciones.**

AppKiretra, versión 0.4.0. PostgreSQL aislado en 55432 con Alembic 0005 y FastAPI en 8000. [Inicio local](../README.md) y [guía de la agenda](sprints/sprint-04.md).

- Agenda compartida con navegación diaria y semanal, filtro profesional, control de solapes, asistencia y atención directa. Abrir o cerrar una sesión ya es posible desde Agenda. Reutilizar la tabla sesion y sus claves. Evitar duplicar los flujos de apertura y cierre.
- Fase 5: revisar RF04, RF05, F04, RN02 y RN03. Incorporar observaciones, evaluaciones y consulta de sesiones desde la ficha, preservando responsable, programado y profesional efectivo. Aplicar la siguiente migración 0006. La integración con videos y mediciones corresponde a fases posteriores.
- Confirmar con el centro la regla provisional de solapes y la ficha general. El sistema todavía no administra jornadas ni feriados. Solo usar datos ficticios. Desactivar demo antes de introducir datos reales.
- Verificar con ./.venv/Scripts/python -m pytest backend -q, npm.cmd --prefix frontend run build y npm.cmd --prefix frontend test. Reiniciar la API tras modificar Python. Actualizar documentación y comprobar el SHA de GitHub al publicar.
