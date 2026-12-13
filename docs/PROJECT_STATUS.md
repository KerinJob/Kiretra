# Estado al 13 de diciembre de 2026

**Fase 7 implementada. Sigue la fase 8 de validación y entrega.**

AppKiretra 0.7.0. PostgreSQL local en 55432 con Alembic 0009 y FastAPI en 8000. [Inicio local](../README.md), [sprint 7](sprints/sprint-07.md) y [plan de pruebas](testing/test-plan.md).

- La ficha del paciente permite comparar dos sesiones con mediciones confirmadas para igual movimiento y lado. La tabla enlaza las atenciones originales. La variación se calcula sin interpretación clínica. Ver backend/evolution.py y frontend/src/Evolution.tsx.
- Para fase 8 preparar instalación, manuales, prueba de respaldo y restauración aislada, F06 y formularios de validación. El ensayo con cámara física, A-01 y A-02 con tres fisioterapeutas y el piloto supervisado con cinco adultos requieren participación real y consentimiento. Mantener fuera del repositorio los datos y evidencias identificables.
- La siguiente migración disponible es 0010. Verificar con ./.venv/Scripts/python -m pytest backend -q, npm.cmd --prefix frontend run build y npm.cmd --prefix frontend test. Aplicar migraciones y reiniciar la API con ./Start-Kiretra.ps1, actualizar documentación y verificar el SHA publicado.
