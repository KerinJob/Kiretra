# Protocolo de captura y cálculo 2D · Borrador 0.1

Objetivo técnico: obtener una proyección comparable con la posición observada por el fisioterapeuta. No establece rangos normales ni prescribe movimientos. El profesional supervisa y determina la posición que el voluntario puede adoptar. Suspender ante molestias.

## Preparación propuesta

1. Documentar consentimiento, finalidad, acceso y eliminación. Identificar participante por código, movimiento, lado anatómico, repetición e intento. Una persona y una repetición por clip, sin audio.
2. Usar soporte fijo, iluminación uniforme, fondo sin obstáculos y ropa que permita distinguir los segmentos. Mantener el eje óptico perpendicular al plano. Empezar a unos 3 m, con lente a la altura de la articulación. Ajustar para evitar recortes y anotar distancia y altura reales. Marcar posiciones para repetirlas.
3. Ensayar captura horizontal de 1280 × 720 a 30 fps y posición objetivo sostenida unos 2 s. Registrar resolución, orientación y tiempos reales. Son valores iniciales de ingeniería. Probarlos antes del piloto y congelar la configuración. Evitar inversión de lado por vista espejo.
4. Mantener el tronco visible y estable. Registrar una posición inicial y el desplazamiento hacia la posición acordada, sin forzar amplitud. Si el profesional o goniómetro ocultan referencias, repetir sin perder el intento original.

| Prueba | Encuadre inicial propuesto | Puntos A, B, C del mismo lado | Convención propuesta |
|---|---|---|---|
| Flexión de codo | De perfil, lado evaluado hacia la cámara, brazo junto al tronco, codo inicialmente extendido según posibilidad, antebrazo en plano sagital | Hombro, codo, muñeca | 180° menos el ángulo interno, extensión alineada como 0° |
| Abducción de hombro | De frente, brazo inicialmente junto al tronco, elevar lateralmente en plano frontal sin inclinar el tronco | Cadera, hombro, codo | Ángulo entre referencia de tronco y brazo, brazo alineado hacia abajo como 0° |

La segunda medida aproxima el brazo respecto del tronco. No aísla la articulación glenohumeral. La proyección 2D no distingue toda rotación fuera del plano ni caracteriza hiperextensión. Revisar la convención del goniómetro antes de comparar.

## Implementación por etapas

La [geometría 2D y las guías sintéticas](angular-calculation.md) corresponden a la fase 6.1. La [selección temporal y confirmación](frame-selection.md) están disponibles desde la fase 6.5. Desde 6.6 se [registran los intentos](measurements.md) y el resultado confirmado en la evaluación.

- Decodificar la toma web con PyAV en memoria, corregir orientación y conservar tiempo de presentación en milisegundos. Ejecutar Pose Landmarker en modo VIDEO con tiempos crecientes. Usar solo coordenadas de imagen. Para puntos normalizados multiplicar x por ancho e y por alto antes del cálculo.
- Verificar lado, presencia, visibilidad, coordenadas finitas y segmentos no degenerados. Ensayar umbral de visibilidad 0,7 por punto, estudiar pérdidas antes de fijarlo y registrar la versión. Una detección confiable no acredita una postura correcta.
- Calcular u = A − B y v = C − B. Si alguna norma es nula o demasiado pequeña para el criterio calibrado, devolver incidencia. En otro caso θ = acos(clamp((u · v) / (‖u‖ ‖v‖), −1, 1)) × 180 / π. Aplicar la convención de la tabla. Redondear solo al presentar.
- Probar ventanas continuas de 0,5 s con todos los puntos válidos dentro de la posición objetivo marcada. Proponer el fotograma más cercano a la mediana de la ventana de menor dispersión angular. Desempatar por el primer instante. Excluir la posición de partida. Sin ventana suficiente, exigir revisión de fotograma válido o repetir.
- Mostrar segmentos, lado y momento al fisioterapeuta. Guardar solo tras confirmar. Si faltan puntos, nunca interpolar una lectura para el piloto. Registrar la causa y ofrecer otra toma.

## Evidencia y límites

[Estudio de medición del miembro superior mediante seguimiento de pose y goniometría fotográfica](https://pmc.ncbi.nlm.nih.gov/articles/PMC9490917/) utilizó 3 m, altura fija de 1,5 m y vistas por plano. Comparó sobre imágenes con otro sistema. Su precisión no se transfiere a Kiretra. La altura adaptada, resolución, tiempos, puntos y umbrales aquí planteados son hipótesis de implementación.

[Guía oficial de Pose Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker/python) documenta el modelo y las salidas. La transformación angular y selección de instante pertenecen a Kiretra.

Antes del piloto, probar ambos lados, vistas oblicuas, oclusión, posiciones iniciales y ángulos conocidos. Registrar cambios, cerrar versión de protocolo y seguir el [plan de validación](../testing/test-plan.md).
