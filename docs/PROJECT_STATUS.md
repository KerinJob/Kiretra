# Estado al 13 de diciembre de 2026

**Fase 3 implementada. Siguiente incremento: fase 4, agenda y citas (RF03 y F03).**

Abrir AppKiretra con PowerShell 7.4 o superior. [Arranque y cuentas](../README.md). PostgreSQL aislado en 55432, Alembic 0004 y FastAPI en 8000. El directorio de pacientes cuenta con búsqueda, filtros, alta, ficha compartida, edición, responsable y estado reversible. [Evidencia F02](sprints/sprint-03.md).

- Para la agenda revisar RN01, RN02, D04 y D06. Reutilizar paciente.id y fisioterapeuta.id. Guardar por separado el responsable habitual, el profesional programado y, en fase 5, quien atiende. Prever atención sin cita y sustituciones. Confirmar la política de simultaneidad del centro.
- Desde la raíz ejecutar ./.venv/Scripts/python -m pytest backend -q, npm.cmd --prefix frontend run build y npm.cmd --prefix frontend test. Reiniciar la API después de cambiar código Python. Las pruebas usan fichas sintéticas, consumen códigos y limpian sus datos.
- La cuenta demo de esta PC es exclusivamente para desarrollo. Desactivarla antes de usar información real. El centro aún debe revisar la ficha provisional. Siguen pendientes agenda, evaluaciones, procesamiento angular, comparación y validación.
