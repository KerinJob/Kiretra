# Fase 6.2 · Integración de MediaPipe

Versión 0.6.2 del 13 de diciembre de 2026. Integración del adaptador de pose con la geometría de la fase 6.1. Sin cambios de base de datos.

## Qué probar

En Estado del sistema pulsar **Probar detección**. Se genera una secuencia de seis fotogramas a diez cuadros por segundo. Cambiar entre los instantes para consultar la cantidad de puntos y las lecturas de ambos lados. Las dos primeras muestras son negras y las cuatro siguientes repiten una imagen pública de referencia.

| Tiempo en ms | Resultado observado en la PC de desarrollo |
|---|---|
| 0 y 100 | Ninguna persona detectada. Las cuatro lecturas quedan sin valor |
| 200, 300, 400 y 500 | Una pose, 33 puntos y cuatro lecturas por cuadro |

Se comprobó el recorrido de inicio de sesión, ejecución local, cambio de instante y vista móvil de 375 px en Edge. La aplicación no solicitó permiso de cámara. No se guardaron ejemplos en el historial clínico.

## Evidencia técnica

- MediaPipe 1.4.0, OpenCV 5.1.0, Pose Landmarker Lite en CPU y algoritmo 2d-1.0. El archivo temporal se elimina después del procesamiento.
- Ensayo adicional con los dos GIF de Kiretra en orden temporal. Para el lado derecho, la ilustración de hombro dio 60 lecturas de 60. La de codo dio 58 de 60 y dos incidencias sin persona. Se conservaron intervalos variables de 850 y 50 ms.
- En el cuadro 30 de las ilustraciones, el modelo estimó aproximadamente 95,2° de flexión y 98,7° de abducción, frente a los valores gráficos construidos de 120° y 90°. El modelo infiere puntos sobre un dibujo estilizado. Esas diferencias no representan un error medido frente al goniómetro ni permiten ajustar un factor de corrección para pacientes.
- LiteRT registró advertencias sobre tensores dispersos y proyección de regiones normalizadas. Antes del piloto se debe verificar el comportamiento con encuadres y orientaciones de cámara reales.

## Pendiente

En 6.3 se añadirán captura y carga bajo consentimiento. Las pruebas I-01 e I-02 completas requieren todavía video de usuario, revisión, almacenamiento y recuperación. El piloto con voluntarios y la aceptación de fisioterapeutas continúan pendientes.

[Especificación técnica y reproducción](../computer-vision/pose-frames.md)


Resultado del incremento: 42 pruebas de backend y 5 recorridos de Edge aprobados, compilación TypeScript y Vite correcta y dependencias Python sin conflictos.
