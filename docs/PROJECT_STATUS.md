# Estado al 12 de diciembre de 2026

**Fase 1 terminada. Próxima tarea: fase 2, autenticación individual de fisioterapeutas.**

El proyecto activo es AppKiretra. El [inicio local](../README.md) abre una pantalla de estado con catálogo real en PostgreSQL. [Sprint 01](sprints/sprint-01.md) detalla entorno y pruebas. No hay información clínica, cuentas ni medición angular en esta versión.

- Para continuar consultar RF01 y F01, D03 y D11. Diseñar alta local, migración de fisioterapeutas y accesos, hash Argon2id y pruebas de revocación. Proteger las rutas privadas antes de agregar pacientes.
- Comandos de referencia desde PowerShell 7.7 en la raíz: ./Start-Kiretra.ps1, ./.venv/Scripts/python -m pytest backend, npm.cmd --prefix frontend test.
- La interfaz se sirve compilada. Tras cambios ejecutar npm.cmd --prefix frontend run build. PostgreSQL aislado en 55432 y FastAPI en 8000.
- Pendientes posteriores: ficha real, solapes de agenda, módulo interno del piloto, logo y calibración. La inferencia positiva de la fase 1 no sustituye el piloto.
