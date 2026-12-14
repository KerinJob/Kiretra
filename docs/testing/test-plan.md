# Plan de pruebas y piloto

F01 aprobado en desarrollo el 12 de diciembre de 2026 según [el sprint 02](../sprints/sprint-02.md). F02 aprobado en desarrollo el 13 de diciembre de 2026 según [el sprint 03](../sprints/sprint-03.md), con conservación de la ficha. La fase 5 verifica también el historial del paciente inactivo. F03 aprobado en desarrollo el 13 de diciembre de 2026 según [el sprint 04](../sprints/sprint-04.md). F04 aprobado en desarrollo el 13 de diciembre de 2026 según [el sprint 05](../sprints/sprint-05.md). I-01 e I-02 comprobados en desarrollo con los casos de [la fase 6.6](../sprints/sprint-06-6.md). U-01 a U-05 y G-01 aprobados en desarrollo el 13 de diciembre según [la fase 6.1](../sprints/sprint-06-1.md). V-01 y V-02 aprobados en desarrollo según [la fase 6.2](../sprints/sprint-06-2.md). F05 aprobado en desarrollo con cámara simulada según [la fase 6.3](../sprints/sprint-06-3.md). V-03 aprobado en desarrollo el 13 de diciembre según [la fase 6.4](../sprints/sprint-06-4.md). V-04 aprobado en desarrollo según [la fase 6.5](../sprints/sprint-06-5.md). En la [fase 8](../sprints/sprint-08.md) se verificaron RNF07 con datos ficticios y la parte local de F06. Quedan pendientes la cámara física y el retiro de copias externas en campo. Para cada ejecución registrar versión, entorno, fecha, responsable codificado, resultado observado, estado, evidencia e incidencia. Usar datos sintéticos en las pruebas funcionales. Solo la comprobación técnica usa tomas consentidas del piloto.

| Caso | Acción | Resultado esperado |
|---|---|---|
| U-01 | A(1,0), B(0,0), C(0,1) | Ángulo geométrico 90° |
| U-02 | Omitir un punto | Sin ángulo, causa identificada |
| U-03 | Hacer A igual a B | Sin valor numérico por vector nulo |
| U-04 | Probar brazo alineado y ángulo interno de 60° en codo | Según protocolo provisional, flexión 0° y 120° respectivamente |
| U-05 | Comparar coordenadas normalizadas y píxeles en imagen rectangular | Mismo ángulo tras corregir escala |
| G-01 | Reproducir y pausar ambas guías, seleccionar fotogramas y abrir desde una evaluación | Marcadores y ángulos del ejemplo sincronizados, sin crear mediciones |
| V-01 | Procesar el clip de referencia con dos cuadros vacíos y cuatro positivos | Tiempo creciente, ausencia de persona sin ángulo y detección válida por lado |
| V-02 | Probar orientación, espejo, puntuaciones ausentes, varias personas y tiempos variables | Corregir orientación, conservar marcas originales y rechazar lecturas ambiguas |
| V-03 | Reproducir y pausar, mover la barra, alternar trazado y revisar cuadros válidos e inválidos | Tiempo, tres puntos, segmentos, arco y grados coherentes. Sin arrastre de lecturas. Piloto bloqueado hasta confirmar la referencia |
| V-04 | Probar partida, retorno, mediana, empates, cortes y cuadro manual | Propuesta válida dentro del tramo o revisión manual. Selección provisional y confirmación persistente verificadas. Rechazar alteraciones y sesiones cerradas |
| I-01 | Crear paciente, cita, sesión y evaluación. Procesar, confirmar y reabrir historial | Coinciden paciente, sesión, articulación, movimiento, lado y valor |
| I-02 | Ocultar punto requerido y reintentar | Incidencia, ángulo nulo, aviso y segundo intento vinculado |
| I-03 | Comparar dos sesiones compatibles y probar otra de lado distinto | Fechas y valores correctos, incompatible excluida |
| F01 | Ingresar, cerrar, reutilizar sesión y probar cuenta inactiva | Solo acceso activo autorizado |
| F02 | Crear, buscar desde otra cuenta, intentar duplicar documento e inactivar | Ficha compartida, duplicado bloqueado, historial conservado |
| F03 | Probar turnos contiguos, solapados, reprogramados y cancelados | Aplicar RN01 y RN02 incluso con solicitudes concurrentes |
| F04 | Atender sin cita y luego sustituir al profesional en otra cita | Sesiones válidas, identidades y responsable preservados. Notas y evaluaciones recuperables tras el cierre, sin posibilidad de modificación |
| F05 | Grabar, denegar cámara e importar archivo válido o corrupto | Permitir alternativa y mostrar causa si falla |
| F07 | Subir a la ficha, recargar, reproducir, analizar y retirar | Copia sin audio, protegida por sesión. No se puede consultar desde otro paciente. Se conserva la medición tras el retiro |
| F06 | Solicitar video sin sesión y eliminarlo tras validación | Acceso denegado y archivo irrecuperable desde la app, medición conservada |
| A-01 | Registrar evaluación, cargar, revisar y confirmar | El profesional recupera evaluación y valor en el historial |
| A-02 | Buscar y comparar dos sesiones | El profesional identifica fechas, valores y variación |

I-03 verificado en desarrollo con datos sintéticos el 13 de diciembre de 2026. Ver [fase 7](../sprints/sprint-07.md). A-01 y A-02 siguen pendientes de ejecución con los tres profesionales.

## Aceptación

El [procedimiento de campo](campo.md) explica cómo generar fichas fuera del repositorio, registrar incidencias y resumir las diferencias absolutas sin sustituir lecturas ausentes.

Cada uno de los tres fisioterapeutas realiza A-01 y A-02. Por profesional y tarea registrar pasos habituales y fuente, pasos observados, dificultades, comentarios del profesional y motivo si no se ejecutó. Separar observación y opinión. No cronometrar ni atribuir ahorros.

## Ficha externa del piloto

Cinco adultos P-01 a P-05 × dos movimientos × tres repeticiones = 30 pares previstos. Registrar lado por toma. Los reintentos suman grabaciones, no participantes. Obtener consentimiento antes de grabar. Solo los tres fisioterapeutas autorizados y el investigador acceden al material del piloto según su función.

| Código | Lado | Movimiento | Rep. | Intento | Goniómetro ° | Sistema ° | Diferencia ° | Estado | Incidencia |
|---|---|---|---|---|---|---|---|---|---|
| P-__ | — | — | — | — | — | — | — | — | — |

1. El profesional identifica la posición y realiza la lectura manual. El investigador anota la referencia antes de consultar el sistema. Comprobar coincidencia de posición, movimiento, lado y convención.
2. Clasificar cada par como completo, sin sistema, sin goniómetro o sin ambas lecturas. Calcular el valor absoluto de la resta solo para pares completos comparables. Si la posición no coincide, indicar incidencia y excluir del cálculo.
3. Mantener faltantes como nulo y mostrar guion. Para repetir, conservar la fila y agregar otra con igual repetición y nuevo intento.
4. Describir resultados por participante y movimiento, informar faltantes e intentos. No tratar repeticiones como personas independientes ni extrapolar precisión clínica.
5. Guardar fichas completadas fuera del repositorio. Al cerrar la validación eliminar videos, temporales y copias controladas, verificar ausencia y registrar fecha y responsable.
