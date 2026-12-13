# Estado al 13 de diciembre de 2026

**Fase 6.6 implementada. Sigue la fase 7 de historial y evolución.**

AppKiretra 0.6.6. PostgreSQL local en 55432 con Alembic 0009 y FastAPI en 8000. [Inicio local](../README.md), [sprint 6.6](sprints/sprint-06-6.md) y [registro de mediciones](computer-vision/measurements.md).

- Una evaluación agrupa mediciones por movimiento, lado y repetición. Se conserva cada intento analizado y se admite un único resultado confirmado por repetición. La consulta incluye incidencias, autor e instante. Sin archivos de video en la historia.
- Para la fase 7 partir de backend/measurements.py, backend/sessions.py y frontend/src/Measurements.tsx. Cubrir RF09, RN05, I-03 y A-02. Comparar únicamente resultados confirmados del mismo paciente, movimiento y lado en sesiones distintas. Elegir explícitamente las repeticiones, mostrar la diferencia posterior menos anterior y ofrecer una gráfica accesible con alternativa textual. No añadir interpretación clínica automática.
- La siguiente migración disponible es 0010. Antes del piloto faltan pruebas con cámara física, profesionales y tomas consentidas. Mantener los datos reales fuera del repositorio.
- Verificar con ./.venv/Scripts/python -m pytest backend -q, npm.cmd --prefix frontend run build y npm.cmd --prefix frontend test. Aplicar migraciones y reiniciar la API con ./Start-Kiretra.ps1, actualizar documentación y verificar el SHA publicado.
