# Entrada de video · Fase 6.3

## Antes de captar o importar

En una evaluación ya registrada, dentro de una sesión abierta, elegir **Capturar video**. Comprobar paciente y motivo, consultar la guía si hace falta y seleccionar movimiento y lado anatómico. Anotar el código del consentimiento documentado y confirmar la supervisión. Usar una referencia de 3 a 64 caracteres sin datos identificativos. Por ejemplo, P-01-TEST para pruebas ficticias.

La constancia registra la declaración del fisioterapeuta y la referencia a un documento custodiado por el centro. No sustituye el consentimiento del participante ni verifica su firma. Para una importación, la autorización debe haberse obtenido antes de la grabación original.

La migración 0007 vincula la constancia a evaluación, versión de sesión, movimiento, lado y acceso autenticado. Se admite repetir una toma con la misma selección durante 15 minutos. Los cambios de contexto requieren una nueva confirmación. El servidor comprueba la vigencia antes de recibir el video y antes de devolver el resumen. Al descartar el clip se conserva la constancia, que no demuestra por sí sola que se realizó una grabación.

## Fuentes y reproducción

- **Usar cámara** pide al navegador únicamente video. La vista en directo permite revisar el encuadre antes de grabar. Detener, cancelar, ocultar la pestaña durante la captura o cerrar el cuadro libera las pistas de cámara. La grabación se detiene al alcanzar unos 29 segundos para dejar margen al último cuadro.
- **Importar video** utiliza el selector del equipo. Si el permiso de cámara se deniega, la importación sigue disponible. La vista previa es local y silenciosa. Se puede reproducir, pausar, girar en pasos de 90° y deshacer el efecto espejo. La cámara no pide micrófono. El decodificador solo procesa video. Si el archivo original tiene audio, sus bytes siguen en el contenedor durante la transferencia local.
- **Analizar toma** envía el contenido al servidor Kiretra del mismo equipo. No se envía nombre de archivo, URL del origen ni ruta del disco. La cámara y el archivo comparten el mismo flujo de validación.
- **Descartar y repetir** libera la vista previa y permite volver a escoger la fuente. El usuario debe eliminar por separado los archivos originales si corresponde según el consentimiento.

## Límites provisionales de desarrollo

| Parámetro | Criterio |
|---|---|
| Formato | MP4 con H.264 o WebM con VP8/VP9, una pista de video |
| Tamaño | Hasta 40 MiB, verificado durante la recepción |
| Resolución | Lado corto de 120 a 1080 píxeles y lado largo de hasta 1920 |
| Duración | Hasta 30 s, con 50 ms de tolerancia de codificación |
| Fotogramas | De 2 a 1800, resolución constante y tiempos crecientes |
| Recursos | Un análisis de captura por proceso. Recepción hasta 60 s y comprobación de plazo de 120 s entre cuadros |

Estos límites acotan el trabajo de desarrollo. Se revisarán con equipos y formatos del centro. Una toma que se reproduce en el navegador puede ser rechazada por el servidor si no cumple los límites o no se puede decodificar. Las comprobaciones de integridad se basan en los cuadros decodificados, el recuento y la duración cuando están disponibles. Un contenedor incompleto que no declare su longitud podría no permitir detectar un final prematuro.

## Contrato local y privacidad

- POST /api/capturas/autorizar recibe evaluacion_id, version, movimiento, lado, referencia y las dos confirmaciones booleanas. Devuelve un UUID y el vencimiento. El acceso se vincula a la cookie original.
- POST /api/capturas/{id}/analizar acepta el cuerpo binario, tipo video/mp4 o video/webm, y los parámetros giro y espejo. Requiere cabecera X-Kiretra y sesión activa. Respuestas de error 401 por autenticación, 409 por cambio de contexto, 413 por tamaño, 415 por tipo, 422 por contenido y 429 por ocupación.
- Para archivos del navegador se usa PyAV con contenedor explícito y flujo de memoria acotado. El giro de metadatos se aplica antes de la corrección manual y la reflexión horizontal. Se reutilizan orient, detector, observe y Observation.angle de la fase 6.2. Se informa resolución, duración, tiempo de proceso, cuadros válidos e incidencias. Una lectura fallida nunca se convierte en cero.
- No hay rutas para descargar la grabación. Kiretra no crea una copia del video en disco ni en PostgreSQL. La aplicación libera el búfer de recepción al terminar y la URL de objeto al descartar, cerrar o desmontar. El original en el equipo y el almacenamiento interno del navegador quedan fuera de este control.
- La referencia del goniómetro del piloto debe anotarse antes de mostrar valores angulares. Desde la fase 6.4, la modalidad se indica en la autorización y el [visor](video-overlay.md) permite revisar ángulos sin guardarlos. Las solicitudes anteriores siguen recibiendo solo el resumen.

Referencias de implementación: [MediaRecorder](https://developer.mozilla.org/en-US/docs/Web/API/MediaRecorder), [liberación de pistas de cámara](https://developer.mozilla.org/en-US/docs/Web/API/MediaStreamTrack/stop) y [PyAV](https://pyav.org/docs/stable/api/video.html).
