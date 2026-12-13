# Fase 6.5 · Selección y confirmación temporal

Versión 0.6.5 del 13 de diciembre de 2026. RF07 y V-04 en desarrollo local. Se mantiene el orden del piloto definido por RN06. [Guía de uso y algoritmo](../computer-vision/frame-selection.md).

## Demostración

Analizar una toma, acotar la posición objetivo y revisar la propuesta. Avanzar o retroceder hasta un cuadro válido y confirmar en pausa. Navegar y volver a la selección. Cambiar la orientación para comprobar que se elimina el resultado anterior.

## Verificación ejecutada

- Pasaron las 49 pruebas con `.venv/Scripts/python -m pytest backend -q`. Se cubrieron empates, retorno a la partida, huecos, falta de estabilidad, cero válido y rechazo de comprobantes alterados o de otra autorización. La API rechazó la confirmación tras cerrar la sesión.
- Compilación correcta con `npm.cmd --prefix frontend run build`. Pasaron los 6 recorridos de Edge con `npm.cmd --prefix frontend test -- --timeout=160000`.
- Se confirmó manualmente un cuadro del MP4 de referencia de cuatro cuadros procesado por el modelo local. La navegación a una propuesta y el ajuste del tramo se probaron con respuesta simulada. Se inspeccionaron las vistas de 1280 × 720 y 375 × 812, esta última con cámara simulada sin persona.
- API local reiniciada, salud HTTP 200. Alembic permanece en 0008.

## Pendientes

La estabilidad angular no garantiza que la postura sea la buscada. El fisioterapeuta debe verificarla. Quedan pendientes la cámara física y la validación profesional. En 6.6 integrar intentos, medición confirmada e incidencias con la evaluación y probar recuperación en la historia (I-01 y A-01).
