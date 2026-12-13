# Sprint 04 · Agenda compartida

Versión 0.4.0 del 13 de diciembre de 2026. Cubre RF03 y F03 e inicia RF04 y F04 con la apertura y el cierre de sesiones. Las observaciones y evaluaciones de la consulta se incorporarán en la fase 5.

## Guía de uso

1. Abrir **Agenda** desde el menú. Inicio presenta el resumen del día. Alternar **Día** y **Semana**, recorrer fechas con las flechas o elegir una fecha. La semana comienza el lunes. Usar el filtro para ver al profesional programado o al que realizó la atención. Actualizar para consultar cambios de otros profesionales.
2. Pulsar **Nueva cita** y buscar un paciente activo por nombre, documento o código. Si aún no tiene ficha, registrarlo en Pacientes. También se puede elegir **Programar cita** desde su ficha. Revisar profesional, fecha e intervalo y añadir un motivo opcional. El rango inicial de 09:00 a 10:00 es editable.
3. Revisar el aviso de cruces antes de guardar. El cálculo se basa en las reservas, sin horarios laborales, feriados ni turnos de personal configurados. El servidor comprueba la disponibilidad final al guardar.
4. Abrir una reserva programada para reprogramarla, cancelarla o marcar inasistencia desde la hora de inicio. Solo se puede iniciar una cita del día actual de Tarija. Para otro día, reprogramar primero.
5. Elegir **Iniciar atención** y revisar quién atiende. Si difiere del profesional programado, registrar la causa. Al elegir **Atender sin cita**, la atención comienza en el momento de confirmar y se solicita el motivo si el profesional difiere del responsable habitual.
6. Abrir el registro en atención y elegir **Finalizar atención**. Una sesión abierta de un día anterior también se puede localizar consultando el día de hoy. El cierre queda vinculado a su fecha de origen.

## Reglas y persistencia

- Horario de America/La_Paz. Cada cita abarca un intervalo dentro del mismo día. Los turnos contiguos son válidos. Las reservas programadas y en atención bloquean al paciente y al profesional programado. Una cancelación, inasistencia o finalización deja de bloquear la franja.
- La migración 0005 habilita btree_gist en la base de Kiretra. Dos restricciones de exclusión sobre rangos semiabiertos controlan solapes incluso con inserciones concurrentes. Los cambios exigen la versión vigente de la cita y bloqueo de fila.
- El inicio de la atención actualiza la reserva y abre la sesión en una única transacción. La relación compuesta entre cita y paciente impide cruzar identidades. Solo se admite una sesión abierta por paciente y por profesional efectivo, y una sesión por cita.
- La sesión conserva al responsable habitual del momento. Una atención directa tiene cita_id nulo. El cierre fija el fin real y completa la cita vinculada. La agenda muestra la reserva con su atención en un único registro.
- La atención directa no reserva un intervalo futuro. Controlar el encaje de una atención espontánea con las próximas citas corresponde al fisioterapeuta. La política de simultaneidad permanece provisional hasta contrastarla con Kinesport.

## API local autenticada

| Método y ruta | Uso |
|---|---|
| GET /api/agenda | desde (fecha), dias (1 a 7) y profesional (UUID opcional) |
| POST /api/agenda/citas | Crear reserva para paciente y profesional activos |
| PUT /api/agenda/citas/{id} | Cambiar horario, profesional programado y motivo. Mantiene el paciente |
| PATCH /api/agenda/citas/{id} | Cancelar o marcar inasistencia |
| POST /api/agenda/sesiones | Abrir desde cita con versión o directamente sin cita |
| POST /api/agenda/sesiones/{id}/cerrar | Finalizar la atención |

## Evidencia de desarrollo

La compilación TypeScript y Vite terminó correctamente. Pasaron las diez pruebas de backend y los tres recorridos de navegador de la versión 0.4.0.

- PostgreSQL 17.5 y Alembic 0005 en la instancia aislada. Las pruebas generan fichas ficticias y limpian únicamente sus propios registros.
- Pytest verifica autenticación, horas inválidas, conflictos por paciente y profesional, citas simultáneas independientes, turnos contiguos, reprogramación, versión obsoleta, cancelación, inasistencia, filtro semanal y dos reservas concurrentes con resultados 201 y 409.
- Se comprueban también paciente incompatible, sustitución y motivo, doble apertura, profesional ocupado, atención sin cita y rechazo de un segundo cierre.
- Playwright en Edge comprueba la reserva desde una ficha, la vista semanal filtrada, el cambio de hora, la cancelación y una atención espontánea a 375 px. También abre y finaliza una cita programada y verifica que ambas atenciones sigan completadas tras recargar. La prueba usa profesionales temporales. La aceptación del centro sigue pendiente.
