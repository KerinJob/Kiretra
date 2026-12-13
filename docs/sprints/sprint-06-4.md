# Fase 6.4 · Video con trazado angular

Versión 0.6.4 del 13 de diciembre de 2026. Cobertura de la parte visual de RF07 y del orden de registro de RN06. Sigue pendiente la selección y confirmación del valor definitivo.

- El visor se integra en la captura de una evaluación, con resumen por toma e indicador por cuadro. El grado del cuadro actual cambia con la reproducción. Las incidencias no heredan el ángulo de un cuadro anterior.
- El modo habitual y el piloto se declaran al autorizar. En piloto hay que confirmar el registro externo de la referencia del goniómetro antes de ver los resultados. La comparación con la referencia permanece fuera de Kiretra.
- La migración 0008 conserva las autorizaciones antiguas en modalidad resumen. El backend rechaza el piloto sin declaración, permite el modo habitual y mantiene la compatibilidad con solicitudes sin modalidad.
- Los datos sintéticos comprueban el cero válido, el orden de puntos y la omisión de coordenadas ante baja confianza. El archivo de referencia se procesa con MediaPipe en el servidor de pruebas. La cámara de Edge se simula con un lienzo sin personas. No se usaron grabaciones clínicas.
- Los recorridos de desarrollo no validan precisión clínica. Quedan pendientes el ensayo con cámara física, la prueba con profesionales y el piloto supervisado.

[Guía de uso, convenciones y contrato de la API](../computer-vision/video-overlay.md)

## Resultado de la verificación

Compilaron TypeScript y Vite. Pasaron 45 pruebas de backend y 6 recorridos en Edge. Se revisaron la vista de escritorio de 1280 × 720 y la vista móvil de 375 × 812. En el recorrido de prueba se reprodujo un MP4 de referencia con cuatro cuadros válidos. Se verificó la búsqueda temporal y la alternancia entre video con y sin trazado.

Para aislar la geometría de la interfaz se simuló una segunda respuesta de cuatro cuadros con giro y espejo. Se comprobó la transición de 0° a una incidencia sin ángulo y después a 90°, y la posición de un marcador con tolerancia de dos píxeles de pantalla. Esta tolerancia solo corresponde al dibujo de prueba, no a la precisión de MediaPipe.
