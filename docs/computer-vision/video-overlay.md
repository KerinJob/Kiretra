# Revisión de la estimación angular · Fase 6.4

## Recorrido en Kiretra

1. En una sesión abierta, guardar una evaluación y pulsar **Capturar video**. Seleccionar movimiento, lado anatómico y uso de la toma. Revisar el consentimiento y la supervisión descritos en [entrada de video](capture-input.md).
2. Importar un clip o grabar con la cámara. Revisar el plano de captura, la orientación y el espejo antes de analizar.
3. En **Evaluación habitual** se puede pulsar directamente **Analizar toma**. En **Piloto con goniómetro** se debe anotar primero la referencia manual para la misma toma, postura y lado en la ficha externa. Solo entonces marcar la confirmación. Si falta la referencia, registrar la incidencia en la ficha del piloto y no confirmar una lectura inexistente.
4. Tras el procesamiento, reproducir o pausar la toma. La barra de tiempo permite revisar otras posiciones. **Ocultar trazado** retira el dibujo para comparar con la imagen original. El panel lateral mantiene el valor del cuadro consultado.
5. Revisar si las referencias coinciden con el cuerpo. Cuando la detección falla, el visor indica el motivo y retira el trazado. Para corregir el giro o espejo hay que volver a analizar. Al descartar, repetir o cerrar se elimina la revisión temporal.

La visualización todavía no selecciona automáticamente un valor representativo, no confirma una medición y no escribe grados en la historia. La lectura clínica corresponde al fisioterapeuta.

## Representación

| Movimiento | Puntos A, B y C | Referencia del arco |
|---|---|---|
| Flexión de codo | Hombro, codo, muñeca | Desde la prolongación de A→B hasta B→C. El brazo alineado en extensión indica 0° |
| Abducción de hombro | Cadera, hombro, codo | Desde B→A hacia B→C. Representa el brazo respecto al tronco |

El vértice B se destaca en amarillo. El trazo verde une los tres puntos. En el codo, la línea discontinua indica la referencia de extensión. El arco amarillo sigue el recorrido de menor amplitud, incluso al invertir el lado. Un valor válido de 0° mantiene los puntos y la etiqueta. El arco de amplitud nula no se dibuja. Las incidencias usan un guion y un mensaje específico. Los grados se redondean solo en pantalla, con un decimal.

## Contrato y sincronización

La revisión 0008 añade modalidad a autorizacion_captura. POST /api/capturas/autorizar acepta habitual, piloto o resumen. Las autorizaciones anteriores y las solicitudes sin modalidad conservan el resumen de la fase 6.3. El servidor consulta la modalidad autorizada. En piloto, POST /api/capturas/{id}/analizar exige la cabecera X-Referencia-Anotada con valor 1. La casilla se restablece para cada toma y después de analizar. Es una declaración profesional. El sistema no recibe ni verifica el documento externo ni el valor manual.

Las modalidades con revisión añaden movimiento, lado, referencias y cuadros al resumen. El orden de referencias determina el orden de las tres parejas [x,y]. Las coordenadas están normalizadas en la imagen corregida por metadatos, giro y espejo. El tiempo se cuenta desde el primer cuadro decodificado. Ejemplo sintético:

```json
[
  {"tiempo_ms":0,"angulo":0,"puntos":[[0.5,0.8],[0.5,0.5],[0.5,0.7]],"incidencia":null},
  {"tiempo_ms":100,"angulo":null,"puntos":null,"incidencia":"sin_persona"},
  {"tiempo_ms":200,"angulo":90,"puntos":[[0.5,0.8],[0.5,0.5],[0.9,0.5]],"incidencia":null}
]
```

- El visor usa el tiempo de presentación que comunica el navegador mediante requestVideoFrameCallback. En navegadores sin esta función utiliza requestAnimationFrame y currentTime. Una búsqueda binaria identifica el último cuadro presentado hasta el instante consultado, sin promediar ni rellenar huecos.
- El SVG usa las dimensiones del video ya orientado. Tanto la imagen como el trazado mantienen su proporción y se centran con los mismos márgenes. Una discrepancia de proporción superior al 1 % bloquea la superposición para evitar mostrar un trazado desplazado.
- El cliente recibe solo los tres puntos necesarios del lado seleccionado para cada lectura válida. No recibe los 33 puntos de la pose completa, otra persona ni otra articulación. El resultado es transitorio y está sujeto al mismo acceso y versión de sesión que la captura.
- La precisión temporal de la navegación depende de las marcas y la capacidad de búsqueda del archivo en el navegador. Este control permite inspección visual. La confirmación de un fotograma concreto corresponde a la siguiente subfase.
