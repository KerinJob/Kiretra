# Registro de mediciones · 6.6

## Flujo del fisioterapeuta

1. Abre una atención con evaluación. En **Capturar video** elige movimiento y lado anatómico. **Nueva repetición** propone el siguiente número para esa combinación. Para repetir una toma sin valor confirmado elige **Reintentar repetición** y su número.
2. Elige uso habitual o piloto, indica la referencia del consentimiento y confirma la supervisión. Usa una toma por repetición. En piloto anota primero la referencia externa de cada toma.
3. Si ya existe un intento, indica el motivo del reintento. Analiza el video. Si faltan lecturas, revisa el aviso y utiliza **Descartar y repetir**. Un fallo conserva las causas y deja el ángulo vacío.
4. Revisa la [propuesta o un cuadro manual](frame-selection.md) en pausa. **Seleccionar cuadro** permite revisar y cambiar antes de guardar. Si navegas, pulsa **Ver selección** para regresar. Comprueba el lado, el número de repetición y el ángulo.
5. **Confirmar y guardar** registra el valor calculado y vuelve a la evaluación. Despliega cada fila de **Mediciones** para consultar fecha, profesional, instante, modalidad, causas y reintentos. La lectura permanece al cerrar la sesión y al consultarla desde la ficha del paciente. Para obtener otro valor usa una repetición nueva.

Cerrar el visor sin confirmar deja el análisis sin valor registrado. Al iniciar otro intento se descarta la revisión anterior de esa repetición. Ante una desconexión al guardar, actualiza la ficha antes de repetir. No se almacena el video, su nombre ni la trayectoria de puntos. Los archivos importados originales permanecen bajo control del profesional.

## API y estados

- POST `/api/capturas/autorizar` vincula repetición positiva, evaluación, movimiento y lado al acceso actual. Para clientes anteriores la repetición por defecto es 1. La modalidad resumen continúa sin crear mediciones.
- POST `/api/capturas/{id}/analizar` abre el intento al recibir el cuerpo completo y antes de decodificar. Los rechazos previos de autorización, tipo o tamaño no son intentos. Para reintentar se requiere el parámetro motivo con uno de los códigos encuadre, orientacion, movimiento, seguimiento, tecnico o revision. La respuesta incluye intento_id, repeticion y numero. Un intento sin lectura o con error de decodificación queda fallido.
- POST `/api/capturas/{id}/descartar` recibe intento_id e invalida la revisión al descartar o cambiar la orientación. El cierre del visor por sí solo mantiene el estado sin confirmar.
- POST `/api/capturas/{id}/confirmar` admite intento_id y comprobante. El servidor verifica la autorización, acceso, sesión abierta, versión y firma del cuadro. Solo se actualiza un intento revisable de esa autorización. Se rechazan ángulos enviados manualmente y confirmaciones repetidas. Si se reinicia el proceso local se debe repetir el análisis sin confirmar.
- GET `/api/sesiones/{id}` incluye intentos por evaluación. La interfaz agrupa por medicion_id y redondea el ángulo solo en pantalla. El profesional que analiza y el que confirma se obtienen del acceso autenticado. Se conserva aparte quién atendió la sesión.

La numeración se serializa en PostgreSQL. No queda una transacción abierta durante la inferencia. Las incidencias de cuadros se resumen por causa y frecuencia. Si el proceso se detiene abruptamente durante el análisis, el intento puede quedar pendiente. Al reintentar esa repetición se registra la interrupción. No se incorporan resultados sin confirmar a la evolución.
