# Fotogramas y puntos corporales · 6.2

## Flujo de procesamiento

1. OpenCV abre un archivo local de prueba con FFmpeg y pide rotación automática según metadatos. Los parámetros giro y espejo corrigen, si hace falta, una rotación adicional en sentido horario y una inversión horizontal posterior. No activar espejo solo porque el reproductor invierte la vista previa.
2. Se conserva el índice desde cero y la posición de presentación en milisegundos informada por el decodificador. El tiempo enviado al modelo se redondea a milisegundos enteros estrictamente crecientes. Si la primera marca falta, se parte de 0. Si otra marca falta, se repite o retrocede, se estima el intervalo a partir de FPS. Sin frecuencia utilizable se detiene el procesamiento. Cada estimación queda identificada. El tiempo original no se reemplaza.
3. Se convierte BGR a RGB. Cada archivo usa una instancia independiente de Pose Landmarker Lite en modo VIDEO con CPU y hasta dos poses. La detección de una segunda persona invalida la lectura. No garantiza identificar a todas las personas presentes.
4. Para una sola pose se conservan las ocho referencias relevantes del conjunto de 33 puntos. Se registra el ancho y el alto corregidos del fotograma. Se excluyen profundidad y coordenadas tridimensionales. Los índices se refieren al lado anatómico de la persona.

| Referencia | Izquierda (I) | Derecha (D) |
|---|---|---|
| Hombro | 11 | 12 |
| Codo | 13 | 14 |
| Muñeca | 15 | 16 |
| Cadera | 23 | 24 |

5. Se pasan las coordenadas normalizadas al [motor angular 2D](angular-calculation.md) con presencia y visibilidad observadas. Se mantienen los umbrales provisionales de 0,70 para ambas puntuaciones y longitudes superiores a un píxel. La validez se decide por movimiento y lado. Una muñeca no visible no impide analizar el hombro si sus tres puntos son válidos.

## Contrato del adaptador

[analyze_file](../../backend/video_frames.py) produce una [Observation](../../backend/pose.py) por cuadro decodificado. El consumidor debe agotar el iterador o cerrarlo con contextlib.closing. No enviar rutas recibidas del navegador. Este adaptador está destinado a archivos locales de prueba controlados.

- index identifica el cuadro. timestamp_ms es el reloj del modelo. source_ms conserva la posición original disponible y timing informa video, origen_estimado o estimado_fps.
- width, height, pose_count y landmark_count describen la entrada y la detección. points contiene únicamente coordenadas x e y normalizadas, visibility y presence. missing describe problemas por referencia.
- angle(movimiento, lado) devuelve geometric, angle, issue y point. No se interpola ni se toma el punto de otra persona, lado o instante. Una lectura ausente conserva null y los 0° geométricamente válidos siguen siendo numéricos.
- sin_persona, varias_personas, punto_ausente, calidad_no_disponible, confianza_insuficiente, coordenada_invalida, fuera_de_cuadro y segmento_degenerado distinguen los fallos de lectura. Los errores técnicos del archivo o modelo detienen la prueba.
- Un final de lectura de OpenCV no distingue siempre un archivo truncado del fin normal. Antes de aceptar archivos de usuario deben validarse formato, integridad, límites y orientación, además del consentimiento.

## Comprobación reproducible en Windows

Desde la raíz, con el entorno instalado:

```powershell
.\.venv\Scripts\python backend/vision_check.py --preparar-ejemplo
.\.venv\Scripts\python backend/vision_diagnostic.py
.\.venv\Scripts\python backend/video_frames.py frontend/public/guias/abduccion_hombro.gif abduccion_hombro D
```

La primera instrucción descarga solo los recursos que falten y comprueba SHA-256. El segundo comando genera un clip efímero y emite un informe JSON. El tercero emite una línea JSON por cuadro, con el resultado para el lado especificado. Admite flexion_codo y abduccion_hombro, D o I, --giro 0/90/180/270 y --espejo. No guardar estas salidas en Git.

La interfaz usa POST /api/vision/comprobar con sesión activa y cabecera X-Kiretra. Ejecuta como máximo un diagnóstico a la vez por proceso, sin aceptar rutas ni clips del usuario. La prueba crea y elimina un MJPEG en una carpeta temporal dentro de %LOCALAPPDATA%\Kiretra. No requiere red tras la instalación. El informe incluye versiones, hash de modelo y lecturas por cuadro. No escribe en fichas clínicas ni persiste mediciones.

## Fuentes y recursos

- [Mapa oficial de Pose Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker) y [guía de integración](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker/python).
- [Propiedades de video de OpenCV](https://docs.opencv.org/4.x/d4/d15/group__videoio__flags__base.html), en particular POS_MSEC, FPS y ORIENTATION_AUTO.
- [Modelo Lite](https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task) e [imagen de referencia de MediaPipe](https://storage.googleapis.com/mediapipe-assets/pose.jpg). Se guardan fuera del proyecto. Los GIF de la fase 6.1 son ilustraciones de desarrollo, sin valor como referencia clínica.
