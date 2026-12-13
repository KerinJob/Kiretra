# Estado al 13 de diciembre de 2026

**Fase 6.2 implementada. Siguiente incremento: fase 6.3, cámara y carga local con consentimiento.**

AppKiretra 0.6.2. PostgreSQL aislado en 55432, Alembic 0006 y FastAPI en 8000. [Inicio local](../README.md), [sprint 6.2](sprints/sprint-06-2.md) y [adaptador por fotograma](computer-vision/pose-frames.md).

- Estado del sistema ofrece una prueba con clip de referencia fijo. El generador analyze_file procesa un archivo local confiable con un detector nuevo por clip. Observation.angle utiliza la geometría 2D de la fase 6.1. Todavía no se reciben videos de usuario.
- Para 6.3 revisar RF06, RF11, RN06, F05 y F06. Validar consentimiento, permisos, formato real, duración, peso, decodificación y rotación. Prever cancelación, liberación de cámara, directorio privado fuera de OneDrive y eliminación de temporales. No aceptar rutas arbitrarias ni enviar archivos a terceros.
- La migración 0007 está disponible para la integración cuando corresponda. Mantener el vínculo evaluación → sesión abierta → paciente. Selección de fotograma y persistencia son 6.5 y 6.6.
- Tras actualizar instalar dependencias y preparar los recursos con ./Start-Kiretra.ps1 -Setup. Verificar ./.venv/Scripts/python -m pytest backend -q, npm.cmd --prefix frontend run build y npm.cmd --prefix frontend test. Documentar el resultado y comprobar SHA remoto.
- Datos exclusivamente ficticios. Convenciones, calidad de detección y precisión siguen pendientes del piloto profesional. Desactivar demo antes de usar datos reales.
