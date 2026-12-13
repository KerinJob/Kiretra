# Fase 6.1 · Geometría y guías de movimiento

Versión 0.6.1. Desarrollo local del 13 de diciembre de 2026. Cobertura matemática parcial de RF07 y preparación visual de RF06. Sin cambios del esquema de datos.

## Uso

1. En Inicio, elegir **Ver guía** en Flexión de codo o Abducción de hombro. En una ficha de atención también se puede abrir **Guía de movimiento** desde una evaluación guardada.
2. Alternar los dos movimientos. La ilustración muestra el lado derecho, los segmentos, el vértice y el arco de referencia. Los grados del ejemplo se calculan con puntos sintéticos.
3. Pausar, reiniciar o desplazar la barra de fotogramas con el ratón o el teclado. Con movimiento reducido activado en el dispositivo, la guía se inicia pausada.
4. Cerrar la ventana con la X o Escape. Consultar una guía no modifica la ficha ni genera una medición.

## Verificación de desarrollo

- U-01 a U-05. Ángulo recto, ausencia de punto, vector nulo, conversión del codo y escala en fotograma rectangular.
- Pruebas adicionales de ambos lados, visibilidad, presencia, puntos fuera de encuadre, datos no finitos, protección de la API y sincronización entre ilustración y datos de ejemplo.
- La animación no constituye una prueba de detección con MediaPipe. La siguiente subfase deberá demostrar que los puntos se pueden obtener de fotogramas reales bajo condiciones controladas.

[Algoritmo, ejemplos y reproducción](../computer-vision/angular-calculation.md)

## Resultado de la versión 0.6.1

Compilación TypeScript y Vite correcta. Pasaron 28 pruebas de backend y 5 recorridos de Edge. Se revisaron las vistas de escritorio y de 375 px. G-01 comprueba los marcadores dibujados en el lienzo, los valores en las posiciones ilustradas, el teclado, los controles, la preferencia de movimiento reducido y el acceso desde una evaluación.
