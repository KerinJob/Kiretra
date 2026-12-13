# Fase 8 · Validación y entrega técnica

Versión 0.8.0 del 13 de diciembre de 2026. Windows, Python 3.11.4, Node 24.13.0, PostgreSQL 17, Alembic 0009 y Edge. Verificación en el equipo de desarrollo. La fase permanece abierta hasta obtener la evidencia de campo.

## Entregables

- [Manual del fisioterapeuta](../manuals/fisioterapeuta.md) para el flujo de atención, revisión de cuadros, confirmación e historial.
- [Manual de operación](../manuals/operacion.md) para instalación, acceso individual, actualización, respaldo y recuperación.
- [Procedimiento de campo](../testing/campo.md) para preparar la aceptación, el piloto y el retiro de archivos. Las fichas se generan localmente con backend/validation.py.
- [Plan de pruebas](../testing/test-plan.md) y [reglas de negocio](../requirements/specification.md).

## Evidencia de desarrollo

Pasaron 54 pruebas con `.venv/Scripts/python -m pytest backend -q` y 7 recorridos de Edge con `npm.cmd --prefix frontend test -- --timeout=200000`. Compiló la interfaz con `npm.cmd --prefix frontend run build`. Se ensayó `backend/backup.py ensayar` y se verificó la generación y lectura de fichas vacías.

Se repitieron npm ci y la compilación en una carpeta temporal. En un entorno nuevo de Python 3.11 se instalaron los paquetes fijados y pip check no encontró incompatibilidades. Con el modelo y la referencia locales ya disponibles, vision_check.py detectó 0, 0 y 33 puntos en los tres cuadros. Se reinició la aplicación y se comprobó HTTP 200 en /api/health.

| Control | Resultado y alcance |
|---|---|
| RNF01 | En un proceso de Python se bloqueó el acceso a direcciones externas mediante un gancho de auditoría para conexiones y resolución de nombres. La carga de la aplicación, la consulta de salud y el diagnóstico visual funcionaron. El ensayo no desconectó la red de Windows ni cubre conexiones nativas de terceros. |
| RNF03 | Se provocó un error después de escribir el ángulo y antes de confirmar la transacción. La API respondió 503 y la lectura quedó revisable y sin valor. Al reintentar simultáneamente dos veces, solo una confirmación se guardó. |
| F06 y RNF02 | La URL directa de video probada devolvió 404. Sin sesión o con la cookie revocada, lectura de la ficha, análisis y confirmación devolvieron 401. Un segundo acceso autorizado recuperó la medición, sin archivo, trayectoria ni comprobante. Edge pudo leer la URL de vista previa antes de confirmar y dejó de poder hacerlo tras el guardado. |
| RNF04 | Los recorridos de Edge incluyen selección por teclado, comparación y comprobaciones móviles. La aceptación presencial sigue pendiente. |
| RNF05 | Dos análisis del mismo MP4 de referencia devolvieron iguales cuatro ángulos de abducción izquierda. El primero fue 98,0186° a 0 ms. Algoritmo 2d-1.0, protocolo de medición 6.6, modelo Pose Landmarker Lite identificado por SHA-256 en backend/pose.py. |
| RNF06 | Clip negro sintético de 320 × 240 y 400 ms procesado en 1343 ms, cuatro cuadros sin persona. Clip de referencia de 1000 × 666 y 400 ms procesado en 984 y 1235 ms, cuatro lecturas válidas por ejecución. Son observaciones puntuales con otras tareas en curso. |
| RNF07 | Se migró desde cero una base ficticia. Se rechazó una copia alterada y se restauró la copia íntegra en otra base. Coincidieron conteos de 11 tablas, secuencia del código de paciente, revisión y vínculos de cuatro intentos con dos mediciones. Se verificó la revocación de accesos y se retiraron las bases y copia temporales. |
| Fichas | Se verificaron 6 filas de aceptación y 30 pares previstos. Las fichas vacías produjeron cero pares completos. Las pruebas ficticias distinguen cero válido, ausencias, posiciones no comparables, reintentos y errores de entrada. |

## Límites de la entrega

El ensayo de recuperación se realizó dentro del mismo clúster. No se reemplazó la base de trabajo ni se produjo una copia de pacientes reales. La aplicación no conserva videos clínicos en el servidor. Revocar una URL temporal no borra originales importados ni copias mantenidas por terceros.

## Cierre pendiente

- [ ] Repetir instalación y arranque sin Internet en la PC del centro y verificar almacenamiento, accesos y restauración local.
- [ ] Probar cámaras físicas y ambos movimientos con el protocolo acordado.
- [ ] Ejecutar A-01 y A-02 con cada uno de los tres fisioterapeutas y registrar dificultades y comentarios.
- [ ] Registrar los pares observados con cinco adultos que hayan consentido. Describir ausencias, reintentos y resultados por movimiento y persona.
- [ ] Verificar el retiro de material externo, documentar incidencias, corregir las que procedan y revisar las evidencias autorizadas.

Los ensayos de desarrollo no acreditan precisión clínica ni aceptación profesional.
