# Interfaz y ficha provisional

## Identidad

Usar una marca textual «Kiretra» con símbolo provisional K en un espacio de 36 × 36 px. Centralizar la marca en un componente reemplazable con nombre accesible. Tipografía de sistema, cuerpo de 16 px y espaciado base de 8 px.

| Uso | Color |
|---|---|
| Botón primario con texto blanco | #15803D |
| Encabezados y foco | #14532D |
| Selección con texto oscuro | #DCFCE7 |
| Superficie y fondo | #FFFFFF y #F8FAFC |
| Texto | #1E293B |
| Error acompañado de explicación | #B91C1C |

En escritorio usar barra lateral, encabezado con profesional activo y área de trabajo. En pantallas pequeñas plegar el menú y apilar los controles debajo del video. Etiquetas visibles, foco por teclado, mensajes junto al campo y confirmación de acciones irreversibles.

## Recorridos

- Inicio muestra jornada, próxima cita y accesos «Buscar paciente» y «Atender sin cita». Si la agenda está vacía, ofrecer programar.
- Agenda alterna día y semana, con filtro por profesional. La cita muestra quién estaba programado y permite elegir quién atiende.
- Pacientes abre búsqueda por código, nombre o documento. La ficha agrupa resumen, citas, sesiones y mediciones. Mantener visible paciente y lado durante la evaluación.
- Medición muestra video con segmentos, línea de tiempo y panel de movimiento, lado y grados. Acciones «Confirmar» y «Repetir toma». Ante fallo mostrar causa y bloquear confirmación.
- Historial presenta dos selectores de sesión, fecha, valor, diferencia y gráfica con tabla equivalente.

## Ficha general propuesta

| Bloque | Obligatorio | Opcional |
|---|---|---|
| Identificación | Código generado, nombres y apellidos, responsable | Fecha de nacimiento, documento y teléfono |
| Ficha general | Ninguno adicional | Antecedentes relevantes compartidos, hasta 2000 caracteres |
| Atención | Profesional real, fecha de inicio | Cita, observaciones, motivo de sustitución cuando aplique |
| Evaluación | Motivo y fecha | Antecedentes relevantes, diagnóstico escrito por el profesional y observaciones |
| Toma | Referencia de consentimiento, movimiento, lado, repetición e intento | Detalle de incidencia |
| Confirmación | Ángulo calculado, instante, profesional y fecha | Observación en la evaluación |

Rechazar fechas de nacimiento futuras y texto obligatorio vacío. Advertir coincidencias de nombre sin bloquear homónimos. No exigir documento si el paciente carece de él. Contrastar los campos con una ficha vacía del centro antes de usarlos con pacientes reales.
