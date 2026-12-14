# Protocolo de validación y registro de evidencias

## Material preparado

Ejecuta desde la raíz, con el entorno instalado.

```powershell
.\.venv\Scripts\python -X utf8 backend/validation.py
```

Cada ejecución crea una carpeta nueva en el directorio local de Kiretra e imprime la ruta. Contiene cuatro CSV en UTF-8, separados por punto y coma. Ábrelos importando las columnas como texto para mantener códigos y separadores decimales. Conserva los encabezados, el orden y la codificación al guardar. Usa una sola carpeta por campaña. No guardes datos personales ni enlaces públicos en las fichas. Mantén las correspondencias entre códigos e identidades bajo custodia separada. Los archivos generados y las evidencias quedan fuera de Git.

| Archivo | Uso |
|---|---|
| control.csv | Fecha, versión, entorno, responsable, resultado observado, estado, evidencia e incidencia por comprobación técnica |
| aceptacion.csv | Seis filas para las dos tareas de cada profesional, F-01 a F-03 |
| piloto.csv | 30 filas iniciales para cinco participantes, dos movimientos y tres repeticiones |
| retiro.csv | Seguimiento de consentimiento y retiro por código, medio y copias. Agrega filas por soporte cuando corresponda |

## Antes de recoger datos

- Identifica versión, PC, navegador, cámara y responsable. Confirma que cuentas, almacenamiento y referencias de consentimiento están preparados. Desactiva la cuenta de demostración antes de trabajar con participantes.
- En una PC autorizada, realiza el arranque normal sin Internet después de instalar los recursos. Comprueba acceso, diagnóstico local, navegación y salida. Registra cualquier dependencia externa observada. Evita interrumpir otras actividades del equipo.
- Con permiso y supervisión, prueba la cámara física para ambos movimientos según el [protocolo de captura](../computer-vision/capture-protocol.md). Revisa encuadre, lateralidad, giro, reloj del visor, estabilidad, oclusiones, calidad y liberación de cámara al salir. Registra resultados por movimiento. No declares validado un umbral a partir de la prueba sintética.
- Ejecuta el [ensayo de recuperación](../manuals/operacion.md) con datos ficticios. Registra resultado y versión del esquema. Usa los estados pendiente, aprobado, fallido o no ejecutado con motivo.

## Aceptación con profesionales

Cada profesional realiza ambas tareas con una ficha ficticia preparada. Para A-02 deja dos atenciones del mismo movimiento y lado, varias repeticiones y otro lado para contraste. Recoge primero los pasos habituales y su fuente. Durante la ejecución, anota los pasos observados y las dificultades. Después solicita su opinión. Si la tarea se interrumpe, registra el punto y motivo. No atribuyas ahorros de tiempo.

- **A-01**. Localizar al paciente, abrir una evaluación, procesar una toma autorizada, seleccionar y confirmar el cuadro. Reabrir la ficha e identificar el valor y el intento utilizado.
- **A-02**. Localizar dos atenciones compatibles, elegir repeticiones y explicar fechas, valores y variación. Abrir una atención desde la tabla para contrastar el origen. Comprobar que el otro lado no se mezcla.

## Piloto externo

1. Solo con consentimiento documentado y supervisión del profesional. Usa P-01 a P-05. La ficha de retiro registra la referencia del documento y no sustituye el consentimiento. Conserva el código y la repetición de la fila correspondiente. Introduce fecha, profesional F-01 a F-03 y lado D o I.
2. El investigador anota el goniómetro en la ficha externa antes de revelar el ángulo de Kiretra. Una lectura de 0 es un valor. Si falta una lectura, deja el campo vacío y explica la incidencia. Si falta la manual, no marques una referencia inexistente en Kiretra.
3. Con ambas lecturas, registra en misma_posicion **si** cuando sean comparables y **no** si difieren en posición. Explica toda exclusión. No fuerces una comparación. Los campos de ángulo admiten números de 0 a 180 sin símbolo de grado, con punto o coma decimal.
4. Para un reintento tras fallo o posición no comparable, agrega otra fila al final con igual código, movimiento, repetición y lado. Incrementa intento desde 1 sin saltos. Conserva la fila original y vuelve a anotar la referencia antes de consultar el resultado. No repitas una pareja completa para sustituir un resultado desfavorable.
5. Copia la ruta impresa, guarda y cierra el CSV y ejecuta el comando siguiente con tu ruta.

```powershell
.\.venv\Scripts\python -X utf8 backend/validation.py --resumir "C:\ruta\de\validacion\piloto.csv"
```

El resumen se escribe en una carpeta nueva. Contiene una fila por repetición prevista, número de intentos, estado del último intento, lado y diferencia absoluta en grados para pares completos. Las filas sin llenar siguen pendientes. Las ausencias y las posiciones no comparables quedan sin diferencia. Contrasta con el registro íntegro, describe por persona y movimiento y documenta todos los fallos. Las repeticiones de una persona no son participantes independientes. Estos resultados descriptivos no acreditan precisión clínica.

## Cierre y retiro

- Para F06 distingue la revisión temporal de la copia guardada con consentimiento. Verifica que la papelera retire esta última de la ficha y que su dirección deje de entregar el contenido. Comprueba que al cerrar desaparece la revisión temporal y que la medición confirmada sí se recupera con acceso autorizado. Cierra la sesión de usuario y comprueba que no se puede consultar la ficha. Registra fecha y resultado.
- Inventaría archivos importados, copias controladas y temporales externos del piloto. El responsable autorizado comprueba el alcance del consentimiento, retira el material al finalizar según el protocolo y registra medio, copias, fecha, responsable y verificación. Si un original pertenece a terceros, coordina con su custodio. No elimines fichas clínicas para simular el retiro de video.
- Deja abierta cualquier incidencia sin resolver. Antes de cerrar la fase contrasta control.csv, aceptacion.csv, piloto.csv y retiro.csv con el [plan de pruebas](test-plan.md). Solo incorpora a la documentación de entrega los resultados autorizados y anonimizados.
