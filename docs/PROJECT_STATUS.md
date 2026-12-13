# Estado al 12 de diciembre de 2026

**Fase 2 terminada. Próxima tarea: fase 3, pacientes compartidos (RF02 y F02).**

Inicio local en AppKiretra con ./Start-Kiretra.ps1 desde PowerShell 7.4 o superior. [Instalación y cuentas](../README.md) y [evidencia de F01](sprints/sprint-02.md). Alembic 0002, PostgreSQL 55432, FastAPI 8000 y React compilado. Panel con catálogo, perfil, estado y cierre. La medición angular está pendiente.

- Antes de implementar RF02 revisar la ficha provisional, D03, D04, D07 y el diccionario. Preparar migración 0003 y pruebas para responsables, homónimos, duplicados y conservación del historial. Proteger cada endpoint con require_profile y comprobar que dos fisioterapeutas activos pueden consultar la ficha.
- Ejecutar desde la raíz ./.venv/Scripts/python -m pytest backend -q, npm.cmd --prefix frontend run build y npm.cmd --prefix frontend test. Reiniciar la API al cambiar Python.
- El equipo del proyecto tiene una cuenta ficticia de demostración local. No se instala en otros equipos. Desactivarla antes de cualquier uso con datos reales. Usar datos sintéticos durante el desarrollo.
- Pendientes posteriores: ficha real, solapes de agenda, módulo del piloto, logo definitivo y calibración de captura.
