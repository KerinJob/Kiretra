# Historial de cambios

## 0.9.0 · 2026-12-13

- Acceso a videos desde Inicio, menú, ficha del paciente y atención. Videoteca con consentimiento de conservación, reproducción sin audio y retiro.
- Análisis del archivo guardado en una evaluación existente o nueva y acceso al resultado desde el video.
- Migración 0010. Los respaldos clínicos excluyen los archivos de video. Las capturas temporales siguen disponibles.
- Retiro de las comprobaciones técnicas del menú profesional.

## Fase 8 · 2026-12-13

- Ensayo aislado de respaldo y recuperación con control de integridad, verificación de relaciones y revocación de accesos en la copia.
- Fichas externas de aceptación, piloto, verificación técnica y retiro. Resumen por repetición compatible.
- Manuales de uso y operación, pruebas de acceso revocado y liberación del video en el navegador. Pendiente la ejecución en campo.

## Fase 7 · 2026-12-13

- Comparación de dos sesiones desde la ficha del paciente con selección de movimiento, lado y repetición.
- Gráfica angular y tabla con fechas, valores y enlaces a las atenciones. Variación con signo calculada por el servidor.
- Solo se utilizan mediciones confirmadas. Sin cambios en la base de datos.

## Fase 6.6 · 2026-12-13

- Registro por evaluación, movimiento, lado y repetición con Alembic 0009.
- Confirmación única de un cuadro verificado, historial de intentos e incidencias y motivo obligatorio al reintentar.
- Consulta desde la sesión abierta o cerrada. Los videos se procesan en memoria.

## Fase 6.5 · 2026-12-13

- Propuesta de cuadro representativo con exclusión de la posición inicial y ajuste del tramo objetivo.
- Navegación cuadro a cuadro, indicador de visibilidad y presencia y confirmación temporal verificada por el servidor.
- Sin cambios en la base de datos.

## Fase 6.4 · 2026-12-13

- Superposición en video de puntos del lado elegido, segmentos, arco y ángulo con control de tiempo.
- Visualización de incidencias por cuadro y función para ocultar el trazado.
- Migración 0008 para distinguir uso habitual, piloto y resumen anterior.

## Fase 6.3 · 2026-12-13

- Captura de cámara sin audio e importación local de MP4 y WebM desde evaluaciones abiertas.
- Migración 0007 y control de vigencia del consentimiento declarado por el profesional.
- Vista previa, rotación, espejo, procesamiento transitorio en memoria y resumen de incidencias.

## Fase 6.2 · 2026-12-13

- Lectura secuencial con OpenCV y detección en CPU con MediaPipe, separada por clip.
- Selección anatómica de lado, control de calidad, orientación y marcas de tiempo.
- Diagnóstico en Estado del sistema con un clip local de referencia y pruebas de integración.

## Fase 6.1 · 2026-12-13

- Cálculo 2D de flexión de codo y abducción de hombro con selección de lado y corrección de escala.
- Guías GIF originales con control por fotograma y valores ilustrativos desde Inicio y las evaluaciones.
- Pruebas geométricas, sincronización de las guías y separación entre incidencias y cero válido.

## Fase 5 · 2026-12-13

- Módulo de sesiones con historial por paciente y enlaces desde la agenda.
- Migración 0006 para observaciones y evaluaciones, con autor, último editor y versión.
- Protección ante guardados simultáneos y cambios tras el cierre. Recorrido F04 en API y Edge.

## Fase 4 · 2026-12-13

- Agenda diaria y semanal, filtros, resumen de hoy y programación desde la ficha.
- Migración 0005 con control de cruces simultáneos y sesiones con o sin cita.
- Reprogramación, cancelación, inasistencia, sustituciones y cierre. Pruebas F03 en API y Edge.

## Fase 3 · 2026-12-13

- Directorio de pacientes con ficha general, responsable, búsqueda y filtros.
- Migraciones 0003 y 0004, control de duplicados y versiones, inactivación reversible.
- Pruebas de acceso compartido y recorrido F02 en Edge.

## Corrección de acceso demo · 2026-12-13

- El script de copia consulta la carpeta local de Windows y LOCALAPPDATA. Si falta la credencial, indica dónde buscó. Los mensajes se guardan en UTF-8 con BOM para Windows PowerShell 5.1.

## Fase 2 · 2026-12-12

- Cuentas individuales desde consola, migración 0002, sesiones revocables y rutas protegidas.
- Acceso, inicio, perfil, estado y cierre con navegación adaptable.
- Pruebas F01 y documentación de cuentas y demostración.

## Fase 1 · 2026-12-12

- Inicio local con PowerShell, PostgreSQL aislado y migración 0001.
- API de disponibilidad y pantalla React con recuperación de errores.
- Pruebas de API y navegador e inferencia de MediaPipe con verificación del modelo.

## Fase 0 · 2026-12-12

- Se establecieron las instrucciones de continuidad y el plan incremental.
- Se documentaron requisitos, flujos, arquitectura local, datos e interfaz provisional.
- Se propusieron el protocolo 2D, las pruebas de software y la ficha del piloto.
- Se definieron exclusiones para proteger datos locales en el repositorio público.
