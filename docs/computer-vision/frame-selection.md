# Selección de fotograma · 6.6

## Revisión en la evaluación

1. Sigue el [protocolo de captura](capture-protocol.md). Incluye la posición de partida estable. En piloto, anota la referencia externa antes de consultar la estimación.
2. Tras analizar, comprueba el lado, el movimiento y el trazado en el [visor](video-overlay.md). La propuesta inicial explora el video completo. Una pausa intermedia también puede ser estable.
3. Abre **Delimitar tramo**. Pausa y pulsa **Marcar inicio** y **Marcar fin** en los límites de la postura que quieres revisar. Solo entran ventanas completas del tramo. **Todo el video** restablece ambos límites.
4. Pulsa **Ir a la propuesta** o usa **Anterior** y **Siguiente**. Los botones recorren también los cuadros con incidencias para inspeccionarlos. Si no hay propuesta, revisa manualmente un cuadro válido de la posición objetivo o repite. Si ninguno es válido, repite.
5. Pausa y comprueba el número del cuadro antes de pulsar **Seleccionar cuadro**. La elección queda fija aunque sigas reproduciendo. Usa **Ver selección** para volver al instante elegido o **Cambiar** para elegir de nuevo. Vuelve al cuadro elegido y pulsa **Confirmar y guardar** para incorporarlo a la evaluación.

El porcentaje indica el menor valor de visibilidad o presencia entre las tres referencias del lado elegido. No estima el error angular. La selección sin confirmar se pierde al girar, reflejar, descartar, cerrar o vencer la autorización. La lectura confirmada queda disponible en el [historial de intentos](measurements.md).

## Regla reproducible

- Se usan marcas de presentación relativas en milisegundos. La partida es la mediana desde el primer cuadro hasta el primero que alcanza 250 ms. Si hay una incidencia, una separación mayor de 150 ms o una amplitud superior a 3° en esa referencia, se deja la revisión manual.
- Cada inicio candidato se extiende hasta la primera muestra que cubra al menos 500 ms. Se incluyen ambos extremos. Todos los cuadros deben ser válidos y distar al menos 5° de la partida, también al volver. Una interrupción o un salto mayor de 150 ms corta la continuidad.
- Se admite una diferencia máxima de 3° entre el mayor y el menor ángulo de la ventana. Gana la menor diferencia y después el inicio más temprano. Dentro de ella se propone el cuadro real más próximo a la mediana, con preferencia por el primero en empate. No se interpolan grados.
- Ejemplo a 10 fps con partida de 0°. Para 80, 82, 81, 82, 81 y 83° la mediana vale 81,5°. Se propone el segundo cuadro del tramo con 82°.

Los umbrales técnicos son provisionales. Revisarlos con el equipo del centro y validar la sincronización en cámaras físicas antes del piloto.

## Contrato de análisis

En habitual y piloto, POST `/api/capturas/{id}/analizar` devuelve las ventanas ordenadas con inicio, fin, cuadro y variación angular. Los índices empiezan en cero en la API y en uno en pantalla. Los cuadros válidos incluyen calidad y un comprobante firmado por el proceso local para ese intento. El modo resumen anterior queda sin selección.

El tramo y el estado de reproducción son controles de interfaz. La firma verifica la procedencia de la lectura. La pertinencia del cuadro la determina el profesional. Consulta el [contrato de confirmación](measurements.md).
