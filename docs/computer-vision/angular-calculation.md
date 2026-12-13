# Cálculo angular 2D · Versión 2d-1.0

El módulo [angles.py](../../backend/angles.py) recibe puntos de un fotograma. No depende de OpenCV, MediaPipe ni de PostgreSQL. La interfaz de entrada usa el lado anatómico de la persona (D o I), incluso cuando el video muestra una vista en espejo. El adaptador de la fase 6.2 debe corregir la orientación y asignar los puntos de forma coherente.

## Definición geométrica

B es el vértice. Dados los tres puntos A, B y C, se calculan u = A − B y v = C − B. La función geometric_angle normaliza ambos vectores antes de calcular su producto escalar. Se acota el resultado a [−1, 1] para evitar errores de dominio por redondeo.

θ = acos(clamp((u / ‖u‖) · (v / ‖v‖), −1, 1)) × 180 / π

| Movimiento | A | B | C | Ángulo mostrado |
|---|---|---|---|---|
| flexion_codo | Hombro | Codo | Muñeca | 180° − θ. Con los segmentos alineados en extensión se obtienen 0° |
| abduccion_hombro | Cadera | Hombro | Codo | θ entre la referencia de tronco y el brazo |

La salida está entre 0° y 180°. La API conserva los decimales y la guía formatea a un máximo de un decimal. La proyección no permite distinguir todos los movimientos fuera de plano ni la hiperextensión. La referencia de hombro incluye el tronco. El profesional debe confirmar la convención con el goniómetro antes del piloto.

## Entradas y calidad

- Para puntos normalizados se multiplica x por el ancho e y por el alto del fotograma original, antes de calcular los vectores. Los dos ejes deben quedar en píxeles. No usar las dimensiones CSS del reproductor.
- Solo se seleccionan las tres referencias del mismo lado. Por ejemplo, hombro_D, codo_D y muneca_D. Los nombres técnicos omiten la tilde. No se reemplazan puntos con el lado opuesto.
- visibility y presence se expresan entre 0 y 1. En ejemplos geométricos se admite omitir ambas y se asume 1. El [adaptador de la fase 6.2](pose-frames.md) suministra la calidad observada y rechaza referencias con puntuaciones ausentes.
- Se ensayan mínimos de 0,70 en ambas puntuaciones y longitudes mayores de un píxel en ambos segmentos. Son parámetros de desarrollo pendientes de calibración. La función geométrica aislada usa una tolerancia numérica menor para las pruebas unitarias.
- Ante punto ausente, confianza insuficiente, coordenada no finita, punto fuera del encuadre o vector degenerado, la medición queda en null y se identifica la incidencia. Un ángulo numérico igual a cero puede ser válido.

## API local

POST /api/angulos/calcular requiere sesión activa y cabecera X-Kiretra con valor 1. No guarda resultados ni recibe archivos. Ejemplo sintético de 90°:

```json
{
  "movimiento": "flexion_codo",
  "lado": "D",
  "ancho": 1280,
  "alto": 720,
  "espacio": "pixeles",
  "puntos": {
    "hombro_D": {"x": 250, "y": 100},
    "codo_D": {"x": 250, "y": 350},
    "muneca_D": {"x": 480, "y": 350}
  }
}
```

Respuesta válida:

```json
{"algoritmo":"2d-1.0","geometrico":90.0,"angulo":90.0,"incidencia":null,"punto":null}
```

Un movimiento, lado, espacio o tamaño incompatible devuelve 422. Las incidencias de lectura se comunican en una respuesta 200 con ambos ángulos nulos. GET /api/angulos/guia/{movimiento} devuelve los valores sintéticos sincronizados con los fotogramas de cada guía.

## Guías animadas

[Flexión de codo](../../frontend/public/guias/flexion_codo.gif) y [abducción de hombro](../../frontend/public/guias/abduccion_hombro.gif) son ilustraciones originales generadas localmente. No contienen imágenes de pacientes. Desde la raíz, regenerar ambas con:

```powershell
.\.venv\Scripts\python backend/render_guides.py
npm.cmd --prefix frontend run build
```

El generador y la API usan [guide_motion.py](../../backend/guide_motion.py). Cada ciclo tiene 60 cuadros, con pausas en los extremos. Los máximos ilustrativos de 120° y 90° permiten mostrar la diferencia entre las convenciones. No son objetivos terapéuticos ni límites de aceptación. La referencia espacial está en el [protocolo de captura](capture-protocol.md).
