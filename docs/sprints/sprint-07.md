# Fase 7 · Historial y evolución angular

Versión 0.7.0 del 13 de diciembre de 2026. RF09, RN05 e I-03. El recorrido cubre la preparación de A-02, pendiente con los fisioterapeutas.

## Comparar dos atenciones

1. En **Pacientes** busca una ficha y abre **Evolución angular**. El botón de actualización vuelve a consultar las mediciones. Si la ficha está inactiva, accede desde el filtro de pacientes inactivos.
2. Selecciona **Movimiento y lado**. El número entre paréntesis cuenta sesiones distintas con lecturas confirmadas para esa combinación. Si solo hay una sesión, se informa de la que falta.
3. Elige **Sesión anterior** y **Sesión posterior**. Se proponen la primera y la última disponibles. El orden se determina por el inicio de la atención. Los horarios se muestran en America/La_Paz.
4. Si una sesión tiene varias mediciones compatibles, elige la repetición. Se muestra la modalidad, el valor y el motivo de evaluación. Cuando hay varias evaluaciones compatibles se numeran dentro de la sesión para distinguir repeticiones con el mismo número. Una lectura única se selecciona automáticamente.
5. Pulsa **Comparar sesiones**. El cambio de cualquier selección retira los resultados anteriores. La gráfica horizontal usa una escala común de 0 a 180°. La tabla permite consultar los mismos valores y abrir las fichas de atención mediante sus fechas. El signo de la diferencia se muestra también en texto.

La variación es el ángulo posterior menos el anterior. Por ejemplo, de 100,25° a 85,75° hay una variación de −14,5°. Se usan los valores originales y se redondea solo para presentar. Un signo positivo o negativo no determina por sí solo la evolución clínica.

## Datos y controles

- GET `/api/pacientes/{id}/evolucion` consulta los intentos confirmados de la ficha, incluidos los de atenciones aún abiertas. La consulta abarca todas las sesiones del paciente aunque el listado inferior esté paginado. Los intentos fallidos, descartados y sin confirmar permanecen en la evaluación de origen.
- POST `/api/pacientes/{id}/comparar` recibe dos identificadores de medición en primera y segunda. El servidor recupera las lecturas del paciente, comprueba movimiento, lado y sesiones distintas y las ordena cronológicamente. Si coinciden los instantes de inicio, rechaza la comparación. No recibe ángulos aportados por el navegador.
- Ambas rutas requieren acceso profesional activo. No hay nuevas tablas ni cambios en las mediciones. Se mantiene Alembic 0009.

## Verificación

- Pasaron 52 pruebas de backend con `.venv/Scripts/python -m pytest backend -q`. I-03 cubre autorización, ausencia de datos, ficha inactiva, orden inverso, valor cero, variaciones positivas, negativas y nulas. Rechaza lecturas pendientes, otra ficha, mismo encuentro, lado o movimiento incompatibles.
- Compilación correcta con `npm.cmd --prefix frontend run build`. Pasaron los 7 recorridos en Edge con `npm.cmd --prefix frontend test -- --timeout=180000`. Se usaron fichas sintéticas, selección por teclado y revisión visual de escritorio y móvil. Tras ajustar los encabezados de la tabla a 375 px se repitió el recorrido de evolución y se verificó el enlace a la atención de origen.
- Para A-02, pedir a cada fisioterapeuta que encuentre una ficha, elija resultados compatibles y explique fechas, valores y diferencia. Registrar dificultades y comentarios según el [plan de pruebas](../testing/test-plan.md). No se ha realizado la aceptación profesional ni el piloto.
