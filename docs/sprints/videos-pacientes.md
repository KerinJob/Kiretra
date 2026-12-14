# Videoteca por paciente · 0.9.0

El acceso a la carga está en Inicio, Videos, la ficha del paciente y la atención. Los controles de diagnóstico se reservan al mantenimiento. El profesional puede subir una toma sin crear una atención y decidir después si necesita medirla. [Guía del fisioterapeuta](../manuals/fisioterapeuta.md).

## Flujo y privacidad

- Elige al paciente por nombre, código o documento. Revisa la vista previa, identifica movimiento y lado, indica la referencia y confirma que el consentimiento autoriza conservar la copia. Se guarda solo la pista de video. No se guarda el nombre original.
- El profesional puede abrir la toma y analizarla en una evaluación de la atención en curso. Si no hay atención, puede iniciarla desde una cita de hoy o sin cita y crear una evaluación. La confirmación del ángulo exige el flujo habitual de revisión. En piloto se registra la referencia externa antes del análisis.
- La videoteca muestra un enlace a la última medición confirmada del video. La historia conserva los intentos. La papelera retira el archivo de la aplicación y registra quién lo retiró y cuándo. Las sesiones ya abiertas, los originales y las copias externas requieren control separado.
- La importación desde Capturar video permite procesar sin conservar. No se recuperan los archivos de tomas que ya se habían descartado en versiones anteriores.

## Contrato y pruebas

Las rutas GET y POST de `/api/pacientes/{id}/videos` permiten consultar y guardar. GET y DELETE con el identificador del video permiten reproducir y retirar. Se comprueba el acceso profesional activo. No hay enlaces públicos. Al analizar con video_id se verifica que la autorización corresponda a la misma ficha, movimiento y lado y que los bytes coincidan. El [respaldo de la historia](../manuals/operacion.md) excluye el contenido audiovisual.

F07 se ejecutó en desarrollo con datos ficticios, archivos MP4 y WebM y un archivo de prueba con pista de audio. El ensayo de recuperación sobre el esquema 0010 verificó que se recuperan las relaciones y que no se incluye el archivo de control. Se probaron la cookie revocada, la consulta desde otra ficha, el rechazo de contenido sustituido y la conservación de la medición tras retirar el video.

La primera ejecución de interfaz detectó un problema al localizar la etiqueta del movimiento. Tras corregirla se aprobaron 57 pruebas de backend y 8 recorridos en Edge. Se revisaron las pantallas de escritorio y móvil. Continúan pendientes la cámara física, la aceptación profesional y la validación de campo del protocolo de retiro.

Al ampliar la prueba de interfaz se detectó que un rechazo por análisis concurrente solicitaba un motivo sin haber abierto intento. Se corrigió el tratamiento de la respuesta 429 y se repitió con éxito el recorrido de videoteca, incluido el uso de una evaluación abierta y la segunda repetición.
