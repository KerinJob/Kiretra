# Sprint 01 · Fundamentos locales

**Objetivo**. Verificar el recorrido navegador → API → PostgreSQL y la viabilidad de inferencia local con CPU. Cobertura inicial de RNF01 y RNF03. No se simuló un corte de Internet ni se probó la restauración de respaldos.

## Implementación

- React y TypeScript con Vite, Tailwind y Lucide. El botón de comprobación repite la consulta, limpia resultados anteriores y muestra la hora de la respuesta correcta.
- FastAPI sirve el frontend compilado y GET /api/health. Un 200 devuelve status y movimientos consultados por SQLAlchemy. Un 503 informa indisponibilidad sin exponer detalles internos.
- Alembic 0001 crea movimiento con UUID y código único, y carga las dos pruebas. PostgreSQL 17.5 usa un clúster separado con autenticación SCRAM y rol de aplicación sin privilegios de superusuario.
- Python 3.11.4, MediaPipe 1.4.0, OpenCV contrib 5.1.0.95, NumPy 2.4.6. Node 24.13.0 y npm 10.8.3. Dependencias fijadas en requirements.txt y package-lock.json.

## Evidencia local del 12 de diciembre de 2026

| Prueba | Resultado |
|---|---|
| pip check y compilación TypeScript/Vite | Sin conflictos de paquetes. Compilación correcta |
| Alembic upgrade head y current | Revisión 0001 en la instancia de desarrollo |
| Pytest | Dos casos, lectura del catálogo y excepción simulada de base con respuesta 503 |
| Playwright con Edge | Una prueba, catálogo real, ancho de 375 px, fallo HTTP simulado y recuperación |
| Inferencia VIDEO en CPU | Fotogramas negros a 0 y 100 ms sin detección. Imagen de prueba a 200 ms con 33 puntos |

Los primeros intentos de conexión y pruebas coincidieron con la instalación incompleta de paquetes. Se repitieron al finalizar la instalación. LiteRT emitió avisos de compatibilidad de tensores dispersos y proyección de región. Revisar la proyección antes de validar ángulos sobre cuadros no cuadrados. No se usaron pacientes ni cámara.

## Repetir la prueba de visión

Desde la raíz, ejecutar el bloque en PowerShell. El modelo [Pose Landmarker Lite](https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task) se guarda fuera del repositorio y se verifica por SHA-256. La [imagen de ejemplo de MediaPipe](https://storage.googleapis.com/mediapipe-assets/pose.jpg) es opcional. Sin argumento se verifican solo los dos negativos.

```powershell
$sample = Join-Path $env:LOCALAPPDATA 'Kiretra\sample.jpg'
Invoke-WebRequest https://storage.googleapis.com/mediapipe-assets/pose.jpg -OutFile $sample
if ((Get-FileHash $sample).Hash -ne 'C8A830ED683C0276D713DD5AEDA28F415F10CD6291972084A40D0D8B934ED62B') { throw 'Imagen inesperada' }
.\.venv\Scripts\python backend/vision_check.py $sample
```

La inferencia se verifica por separado. Las fases 6 y 8 deben implementar las mediciones y validar las condiciones clínicas del protocolo.
