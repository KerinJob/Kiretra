# Plan incremental

Fases 0 a 7 implementadas. La fase 8 cuenta con entrega técnica. Quedan pendientes la verificación en el centro, la aceptación y el piloto. Ver [sprint 8](sprints/sprint-08.md). Organizar cada fase en sprints breves con revisión, demostración y retrospectiva. Una fase puede requerir más de un sprint.

| Fase | Entrega | Criterio de salida |
|---|---|---|
| 0 | Documentación y repositorio | Contexto, requisitos, diseño, protocolo, pruebas y continuidad disponibles |
| 1 | Fundamentos | Frontend consulta API local, migración en base aislada, prueba de MediaPipe y dependencias fijadas |
| 2 | Autenticación y navegación | F01, acceso a inicio y cierre de sesión |
| 3 | Pacientes | F02, ficha compartida y responsable |
| 4 | Agenda | F03 y apertura con o sin cita |
| 5 | Sesiones y evaluaciones | F04, sustitución y observaciones persistentes |
| 6 | Medición por video | U-01 a U-05, F05, I-01 e I-02 |
| 7 | Historial y evolución | I-03, selección de repetición y gráfica accesible |
| 8 | Validación y entrega | F06, aceptación, piloto documentado, restauración, instalación y manuales |

## Entregas de la fase 6

| Subfase | Resultado | Estado |
|---|---|---|
| 6.1 | Cálculo angular, U-01 a U-05 y guías GIF | Completada |
| 6.2 | MediaPipe y extracción temporal de puntos 2D por lado | Completada |
| 6.3 | Cámara y carga local con consentimiento | Completada |
| 6.4 | Superposición de segmentos y grados en el video | Completada |
| 6.5 | Propuesta de fotograma y revisión manual | Completada |
| 6.6 | Integración con evaluaciones, registro de mediciones, reintentos e incidencias | Completada |

En cada incremento revisar reglas y privacidad, ejecutar pruebas aplicables, registrar incidencias y actualizar el estado antes del commit. Publicar y comparar SHA local y remoto. Las fechas del piloto dependen de acceso al centro y consentimiento.
