# Sprint 05 · Sesiones y evaluaciones

Versión 0.5.0 del 13 de diciembre de 2026. Cubre RF04, RF05 y el recorrido F04 con datos ficticios en desarrollo local. La integración con video de I-01 sigue pendiente.

## Recorrido del fisioterapeuta

1. Desde Agenda iniciar una atención con o sin cita. Pulsar **Abrir ficha de atención** en el aviso de inicio o en el detalle de la atención. También se puede entrar por **Sesiones** o por el historial de la ficha del paciente.
2. Verificar paciente, fecha, fisioterapeuta responsable al abrir la sesión, profesional programado y profesional efectivo. Los antecedentes generales desplegables corresponden al perfil actual del paciente.
3. Pulsar **Anotar** para guardar observaciones generales de la sesión. Estas notas son independientes de las observaciones de cada evaluación.
4. Seleccionar **Nueva evaluación**. El motivo de consulta es obligatorio. Los antecedentes de esta evaluación, el diagnóstico escrito por el profesional y las observaciones son opcionales. La fecha se obtiene del servidor y se muestra en hora de Tarija. Guardar cada evaluación por separado.
5. Mientras la sesión permanezca abierta, cualquier fisioterapeuta autenticado puede documentarla. La ficha identifica al autor inicial y al último editor de cada evaluación. Las notas generales muestran el último profesional que las guardó.
6. Revisar lo escrito antes de **Finalizar atención**. El cierre requiere confirmación y deja la ficha en modo de consulta. Si otra persona modificó la ficha, conservar el texto pendiente, actualizar y comprobar la versión antes de repetir el cambio. No hay guardado automático ni reapertura.
7. Para consultar una atención anterior, buscar por nombre o código en **Sesiones**, filtrar por estado o entrar a **Pacientes → Ficha del paciente → Historial de sesiones**. Las sesiones siguen disponibles si el paciente queda inactivo.

## Persistencia y concurrencia

La migración 0006 conserva las sesiones de la fase 4 con versión inicial 1 y sin notas. Vincula cada evaluación por UUID a una única sesión, con índice por sesión y fecha. Los datos del paciente y la cita se obtienen a través de la sesión. Una medición futura referenciará evaluacion.id.

El servidor bloquea la fila de sesión durante cada escritura, verifica la versión y comprueba que esté abierta. Una transacción fallida no incrementa la versión. Se rechazan ediciones cruzadas entre sesiones y guardados concurrentes sobre una versión anterior. No existe borrado desde la interfaz ni la API. Se conservan el autor y el último editor, sin historial completo de revisiones de texto.

| Operación autenticada | Resultado |
|---|---|
| POST /api/sesiones/buscar | Filtra por paciente_id, texto o abierta y devuelve diez registros por página con conteo de evaluaciones. Omite notas y diagnósticos |
| GET /api/sesiones/{id} | Ficha de atención, identidad de los profesionales y evaluaciones de la más reciente a la más antigua |
| PATCH /api/sesiones/{id} | Guarda observaciones generales con versión y autor autenticado |
| POST /api/sesiones/{id}/evaluaciones | Registra una evaluación y devuelve la ficha actualizada |
| PUT /api/sesiones/{id}/evaluaciones/{evaluacion_id} | Corrige una evaluación de esa sesión mientras siga abierta |
| POST /api/agenda/sesiones/{id}/cerrar | Cierra la sesión y completa su cita vinculada. Requiere la versión leída cuando existen cambios |

## Verificación local

- PostgreSQL 17, revisión 0006. Pruebas de API con dos cuentas, atención directa y sustitución con cita. Se comprueban separación de autores, cambios de responsable, nota persistente, motivo vacío, asociación inválida, protección al cerrar y recuperación con paciente inactivo.
- Prueba concurrente de dos altas sobre la misma versión. Una se guarda y la otra obtiene HTTP 409 sin crear duplicados.
- Prueba en Edge con vista de escritorio y 375 px. Incluye alta y edición, dos evaluaciones, cierre, recarga, consulta desde paciente inactivo y filtrado de sesiones completadas.
- Las cuentas y los registros temporales se eliminan al concluir las pruebas. Aún corresponde validar la ficha con Kinesport y realizar el piloto de medición.
- Resultado final de la versión 0.5.0. Compilación TypeScript y Vite correcta, 12 pruebas de backend y 4 recorridos de Edge aprobados.
