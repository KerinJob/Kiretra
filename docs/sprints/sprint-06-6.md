# Fase 6.6 · Mediciones, reintentos e incidencias

Versión 0.6.6 del 13 de diciembre de 2026. Alcance de RF07, RF08, RF10, RN04 y RN06. [Guía de registro y contrato](../computer-vision/measurements.md).

## Entrega

- Alembic 0009 incorpora la repetición a la autorización y crea medicion e intento. Se conserva el resultado firmado de un único cuadro al confirmar. La base impide duplicados y valores en intentos fallidos.
- El visor separa selección de confirmación. Permite iniciar una repetición nueva o indicar por qué se reintenta una existente. Cada intento conserva su modalidad, autor y causas.
- El detalle de la evaluación muestra las mediciones y el historial de intentos incluso después del cierre. No se guarda el video, el nombre de archivo ni la trayectoria de puntos.

## Pruebas de desarrollo

Pasaron 51 pruebas con `.venv/Scripts/python -m pytest backend -q`. Se ejecutaron también `npm.cmd --prefix frontend run build` y `npm.cmd --prefix frontend test -- --timeout=180000`.

- I-01 recorre cita, sesión, evaluación y procesamiento del MP4 de referencia con el modelo local. Se comprueban paciente, articulación, movimiento, lado, cuadro, milisegundos y lectura al recuperar la atención cerrada desde otro acceso.
- I-02 simula una muñeca con visibilidad insuficiente y comprueba un segundo intento de la misma medición. Se prueban también un archivo inválido, cuadros sin persona, descarte, reanálisis y dos repeticiones.
- Se verifica una lectura sintética de 0° y dos solicitudes simultáneas de confirmación. Solo una puede guardar. Se rechazan comprobantes cruzados, intentos anteriores, modificaciones del valor y accesos inválidos.
- Playwright en Edge verificó una atención directa con tres intentos. El primero se descartó por cambio de orientación, el segundo no detectó persona en una cámara simulada y el tercero confirmó el cuadro 2 a 100 ms. El valor del MP4 de referencia y las incidencias se conservaron al cerrar y recargar. Se comprobó el ancho de la ficha a 375 px.
- La primera ejecución de Edge falló al localizar la etiqueta exacta de repetición. Se añadió un nombre accesible explícito y pasaron los seis recorridos completos en la segunda ejecución. Compilaron TypeScript y Vite. La API local respondió HTTP 200 con la migración 0009 aplicada.

## Límites y siguiente paso

Las pruebas con datos ficticios comprueban persistencia y navegación. La validación de precisión, la cámara física y la aceptación profesional siguen pendientes. El material de referencia del piloto se gestiona fuera de la aplicación. Continuar en fase 7 con comparación por movimiento y lado.
