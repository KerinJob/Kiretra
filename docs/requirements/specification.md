# Especificación funcional y reglas de negocio

Cada historia describe una necesidad del fisioterapeuta. La última columna vincula el criterio de aceptación al [plan de pruebas](../testing/test-plan.md).

| ID | Como fisioterapeuta quiero… | Criterio observable | Prueba |
|---|---|---|---|
| RF01 | Entrar con mi cuenta | Sesión individual revocable, acceso denegado al cerrar o desactivar | F01 |
| RF02 | Buscar, crear y editar pacientes | Los compañeros encuentran la misma ficha. Inactivar conserva historial | F02 |
| RF03 | Consultar la agenda y reservar | Filtrar por profesional, programar, reprogramar y cancelar sin crear una sesión | F03 |
| RF04 | Atender con o sin cita | Identificar al profesional real y conservar al responsable habitual | F04 |
| RF05 | Documentar la atención | Vincular evaluaciones y observaciones a una sesión abierta | F04, I-01 |
| RF06 | Grabar o importar una toma | Elegir movimiento y lado, revisar video y repetir si falla | F05, I-02 |
| RF07 | Revisar la estimación | Mostrar fotograma, puntos, segmentos y grados. Permitir cambiar fotograma y confirmar | U-01 a U-03, V-03, V-04, A-01 |
| RF08 | Recuperar el resultado | Guardar automáticamente el valor confirmado y sus datos de origen | I-01 |
| RF09 | Comparar sesiones | Mostrar fechas, valores y variación para igual paciente, movimiento y lado | I-03, A-02 |
| RF10 | Reintentar una toma | Registrar el motivo y conservar el intento original sin inventar una lectura | I-02 |
| RF11 | Proteger las grabaciones | Restringir acceso y eliminar archivos al terminar la validación | F06 |
| RF13 | Guardar un video en la ficha | Seleccionar paciente, subir sin abrir una sesión, consultar, analizar y retirar la copia conservando la medición | F07 |
| RF12 | Mostrar el movimiento antes de captar video | Ver una guía lateral o frontal, pausar y revisar el ángulo ilustrativo sin afectar el historial | G-01 |

## Reglas

- RN01. Toda cita registra un paciente, un profesional, inicio y fin posterior. Propuesta D06: dos intervalos se cruzan si inicio A < fin B e inicio B < fin A. Se admiten turnos consecutivos. Las citas canceladas no bloquean la agenda.
- RN02. Una cita programada puede reprogramarse, cancelarse, marcarse como inasistencia o dar lugar a una única sesión. La apertura desde cita vincula ambas en la misma transacción. Cerrar la sesión marca la atención completada. La atención directa deja cita vacía.
- RN03. Sustituir no reasigna al paciente. Registrar quién atendió y motivo. La sesión y la cita deben pertenecer al mismo paciente. Los compañeros pueden consultar antecedentes.
- RN04. Una evaluación admite varios movimientos y repeticiones. Una nueva toma de la misma repetición incrementa el intento. La confirmación conserva el valor calculado sin transcripción. Un fallo conserva la incidencia y el ángulo nulo. Cada reintento exige motivo y cada repetición admite una única confirmación de un cuadro del intento vigente.
- RN05. Comparar solo resultados confirmados de sesiones distintas compatibles. Si hay varios, elegir explícitamente una repetición por sesión. Mostrar valor posterior menos anterior, sin interpretación clínica automática.
- RN06. Un video requiere consentimiento documentado y supervisión. La referencia del piloto se anota antes de revelar el resultado. El procedimiento externo se describe en el plan de pruebas.

- RN07. Nombres, apellidos y responsable activo son obligatorios. Documento opcional, único aun si la ficha está inactiva. Ignorar espacios, puntos, guiones y mayúsculas para comparar documentos. Advertir homónimos sin bloquear registros confirmados.
- RN08. Rechazar nacimiento futuro según America/La_Paz, teléfono inválido y edición basada en versión obsoleta. Conservar código y ficha al cambiar el estado.

- RN09. Horarios de Tarija dentro de un día. Las citas programadas y en atención reservan la franja. La cancelación, inasistencia o finalización la libera. Solo registrar inasistencia una vez alcanzado el inicio.
- RN10. La atención desde reserva se inicia el día previsto. En atención directa se usa la hora del servidor. Cada profesional efectivo y cada paciente pueden tener como máximo una sesión abierta.

- RN11. Una sesión abierta admite varias evaluaciones. Registrar fecha del servidor, profesional autenticado y motivo obligatorio. Mantener observaciones generales separadas de los datos propios de cada evaluación.
- RN12. Comprobar la versión de la sesión al documentar y cerrar. Tras el cierre, conservar las notas y evaluaciones para consulta incluso al inactivar al paciente.

- RN13. Una autorización de captura identifica evaluación, versión de sesión, acceso profesional, referencia de consentimiento, movimiento y lado. Comprobar identidad, vigencia y sesión abierta al recibir y entregar resultados.

- RN14. Asociar la modalidad a la autorización y en piloto exigir la confirmación de referencia externa en cada análisis. Mostrar únicamente el ángulo y los tres puntos requeridos del cuadro válido. Si falta la lectura, retirar el trazado y explicar la incidencia.

- RN15. La conservación de video requiere autorización documentada específica y paciente activo. El análisis exige además evaluación abierta, consentimiento y supervisión. Verificar paciente, lado, movimiento y contenido al asociar un intento. Conservar las mediciones al retirar un video.

## Requisitos no funcionales verificables

| ID | Condición | Verificación |
|---|---|---|
| RNF01 | Ejecución en una PC, servicios limitados a la interfaz local | Probar arranque sin red una vez instaladas las dependencias y el modelo |
| RNF02 | Credenciales individuales, hash Argon2id, permisos por solicitud y acceso privado a archivos | F01 y F06, probar URL directa y sesión revocada |
| RNF03 | Integridad transaccional e historial persistente | Simular doble envío, fallo al guardar y reinicio |
| RNF04 | Navegación por teclado, foco visible, errores textuales, estados identificables sin color | Recorrer A-01 y A-02 con teclado |
| RNF05 | Resultados reproducibles | Registrar versión del modelo, protocolo, algoritmo y tiempo del fotograma. Repetir con datos de prueba |
| RNF06 | Rendimiento medible en el equipo local | Registrar duración, resolución y tiempo de proceso de clips sintéticos. Fijar límites tras la prueba de viabilidad |
| RNF07 | Recuperación ante pérdida local | Restaurar una copia de datos ficticios en una base aislada y comparar conteos y vínculos |
