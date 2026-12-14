# Manual del fisioterapeuta · Kiretra 0.9.0

## Preparar la consulta

1. Abre [Kiretra en este equipo](http://127.0.0.1:8000) e inicia sesión con tu cuenta. Si no aparece la pantalla de acceso, consulta el [manual de instalación](operacion.md).
2. Para conocer el movimiento utiliza **Ver guía** en Inicio o **Guía de movimiento** en la evaluación. La animación es ilustrativa.
3. En **Pacientes** busca por nombre, código o documento. Revisa el código antes de editar una ficha o crear otra con nombre similar. Los profesionales comparten el directorio. Inactivar una ficha conserva su historia.

## Subir y consultar videos del paciente

1. Pulsa **Subir video** en Inicio, **Videos** en el menú o **Subir y ver videos** en la ficha del paciente. Verifica nombre y código. Puedes guardar el archivo antes de abrir una atención.
2. Arrastra el MP4 o WebM o pulsa **Seleccionar video**. Revisa la vista previa, elige movimiento y lado e indica la referencia de consentimiento. Guarda únicamente si el documento autoriza la conservación. La copia en el equipo no incluye la pista de audio.
3. En **Videos guardados**, pulsa **Reproducir** para revisar la toma. Para obtener el ángulo pulsa **Analizar**. Selecciona la evaluación abierta o crea una nueva. Si no existe atención abierta puedes iniciarla con la cita de hoy o sin cita. Revisa la sustitución si corresponde.
4. El movimiento y lado quedan asociados a la toma. Comprueba el consentimiento de análisis y supervisión, el modo habitual o piloto y la repetición. Continúa con el visor. Una vez confirmada la medición, el enlace del ángulo abre la sesión.
5. Para retirar la copia de Kiretra usa la papelera y confirma el paciente. La medición permanece disponible y el original importado sigue en su ubicación. Cierra otras reproducciones abiertas y registra por separado el retiro de copias externas. Los videos no se recuperan al restaurar el respaldo clínico.

Si solo dispones de permiso para analizar, utiliza **Capturar video** en la evaluación. Esta ruta temporal no añade archivos a la videoteca.

## De la agenda a la evaluación

- Con reserva, localiza en **Agenda** el día y profesional. Inicia la atención desde la cita. Sin reserva utiliza **Atender sin cita** y selecciona la ficha. Verifica quién atiende. Si hay sustitución, indica el motivo y conserva al responsable habitual.
- Abre la ficha de atención. **Anotar** registra observaciones de toda la sesión. **Nueva evaluación** registra el motivo y permite completar antecedentes, diagnóstico profesional y observaciones propios de esa evaluación.
- Si otro profesional modificó la ficha, vuelve a abrirla y verifica los cambios antes de guardar. Una sesión cerrada se conserva para consulta.

## Medir y confirmar

1. Dentro de la evaluación pulsa **Capturar video**. Selecciona flexión de codo o abducción de hombro y el lado anatómico del paciente. Comprueba la repetición y la modalidad. Verifica la referencia del consentimiento y la supervisión antes de continuar.
2. Sigue la [guía de encuadre](../computer-vision/capture-protocol.md). Comprueba que el lado, los tres puntos y la orientación coincidan con la toma. Utiliza **Usar cámara** o **Importar video**. Se admiten MP4 y WebM compatibles de hasta 30 segundos, 40 MiB, 1080p y 1800 fotogramas. El archivo importado permanece en su ubicación.
3. En piloto, registra la lectura manual externa antes de revelar la del sistema. Si falta la referencia, deja constancia de la incidencia y omite la confirmación de referencia. No uses un cero para representar una ausencia.
4. Pulsa **Analizar toma**. Revisa el trazado al reproducir y pausar. Puedes delimitar el tramo objetivo, ir a la propuesta o recorrer los cuadros. Si corriges giro o espejo, analiza de nuevo. Una postura estable puede corresponder a una pausa intermedia.
5. En pausa, pulsa **Seleccionar cuadro** y comprueba valor, lado e instante. Usa **Cambiar** para corregir la elección. **Confirmar y guardar** fija un único valor para esa repetición. El visor se cierra y la lectura aparece en **Mediciones**.
6. Si falla, comprueba el encuadre y usa **Descartar y repetir**. Indica el motivo del reintento. Si ya saliste del visor, elige **Reintentar repetición** al volver. Cada análisis conserva sus incidencias. Usa una repetición nueva para obtener otro valor después de confirmar.

## Comparar y cerrar

Abre la ficha del paciente y localiza **Evolución angular**. Selecciona movimiento y lado, sesión anterior y posterior y, si procede, la repetición. Pulsa **Comparar sesiones**. Las fechas de la tabla abren las atenciones. La variación es el ángulo posterior menos el anterior. La interpretación corresponde al profesional. Consulta la [guía de evolución](../sprints/sprint-07.md).

Antes de **Finalizar atención**, revisa notas, evaluaciones y mediciones. Si hubo un corte al guardar, actualiza la ficha antes de reintentar. Cierra la sesión de usuario al dejar el equipo. Sigue el [procedimiento de retiro](../testing/campo.md) para material externo autorizado.

## Incidencias frecuentes

| Situación | Acción |
|---|---|
| Cámara denegada u ocupada | Revisa el permiso del sitio local y cierra otras aplicaciones que estén usando la cámara. También puedes importar una toma autorizada. |
| Sin propuesta estable | Comprueba el tramo y revisa manualmente un cuadro válido o repite. |
| Sin lectura o varias personas | Revisa la incidencia, la visibilidad de las referencias y el encuadre. Conserva el intento fallido. |
| Autorización vencida | Vuelve a la evaluación y autoriza de nuevo. Su vigencia operativa es de 15 minutos. |
| Una sola sesión compatible | Revisa movimiento y lado. La comparación requiere resultados confirmados en dos sesiones distintas. |
| Error de acceso | Solicita al responsable el restablecimiento de tu cuenta individual. |
