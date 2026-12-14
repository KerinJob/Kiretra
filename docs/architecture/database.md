# Modelo relacional propuesto

```mermaid
erDiagram
    FISIOTERAPEUTA ||--o{ PACIENTE : responsable
    FISIOTERAPEUTA ||--o{ CITA : programado
    FISIOTERAPEUTA ||--o{ SESION : atiende
    PACIENTE ||--o{ CITA : reserva
    PACIENTE ||--o{ SESION : recibe
    CITA o|--o| SESION : origina
    SESION ||--o{ EVALUACION : contiene
    FISIOTERAPEUTA ||--o{ EVALUACION : registra
    FISIOTERAPEUTA ||--o{ EVALUACION : edita
    EVALUACION ||--o{ AUTORIZACION_CAPTURA : permite
    ACCESO ||--o{ AUTORIZACION_CAPTURA : confirma
    MOVIMIENTO ||--o{ AUTORIZACION_CAPTURA : identifica
    EVALUACION ||--o{ MEDICION : agrupa
    MOVIMIENTO ||--o{ MEDICION : clasifica
    MEDICION ||--o{ INTENTO : conserva
    INTENTO ||--o| VIDEO : utiliza
    INTENTO ||--o{ INCIDENCIA : explica
```

## Diccionario inicial

Tablas con id UUID como clave primaria y fecha de creación timestamptz. Los campos terminados en _id son referencias. El signo ? indica dato opcional. Presentar fechas en America/La_Paz.

| Entidad | Campos principales | Restricción |
|---|---|---|
| fisioterapeuta | nombre, usuario, password_hash, activo | Usuario único sin distinguir mayúsculas |
| acceso | fisioterapeuta_id, token_hash, expira, revocado | Token único, separado de la sesión asistencial |
| paciente | codigo, nombres, apellidos, nombre_busqueda, nacimiento?, documento?, documento_normalizado?, telefono?, antecedentes?, responsable_id, activo, version, actualizado_en | Código único, documento normalizado único si existe, edición por versión |
| cita | paciente_id, programado_id, inicio, fin, estado, motivo?, version | Fin posterior al inicio, exclusión por profesional y por paciente con btree_gist |
| sesion | paciente_id, cita_id?, responsable_id, atendio_id, inicio, fin?, motivo_sustitucion?, observaciones?, anotado_por_id?, anotado_en?, version | Cita única si existe. Responsable histórico al abrir. Una sesión abierta por profesional y paciente. Versión compartida con las evaluaciones |
| evaluacion | sesion_id, fecha, motivo, antecedentes?, diagnostico_profesional?, observaciones?, creado_por_id, actualizado_por_id, actualizado_en | Requiere sesión abierta para crear o editar. Fecha y autor inicial permanecen al corregir |
| movimiento | codigo, articulacion, nombre, plano | Catálogo cerrado a dos pruebas |
| autorizacion_captura | evaluacion_id, acceso_id, movimiento_id, lado, referencia, version_sesion, modalidad, expira | Modalidad habitual, piloto o resumen. Constancia de consentimiento y supervisión. Vigencia operativa de 15 minutos en el acceso original |
| medicion | evaluacion_id, movimiento_id, lado, repeticion | Combinación única. Lado D o I, repetición positiva |
| intento | medicion_id, numero, estado, angulo?, tiempo_ms?, modelo, algoritmo, protocolo, confirmado_por_id?, confirmado_en? | Número positivo único por medición. Un confirmado como máximo |
| video | intento_id, clave_privada?, formato, duracion_ms, consentimiento_ref, eliminado_en? | Intento único. Anular clave al eliminar |
| incidencia | intento_id, causa, detalle? | Permitir varias causas por intento |
| auditoria | actor_id, accion, entidad, registro_id, fecha | Sin contenido clínico ni contraseñas |

Una medición agrupa intentos de una repetición. El valor histórico se obtiene del intento confirmado. Estados previstos: pendiente, revisable, fallido, descartado y confirmado. El ángulo decimal en grados puede ser cero. Un fallo exige valor nulo y causa. Un confirmado exige valor entre 0 y 180, instante, profesional y fecha.

Usar clave foránea compuesta para comprobar paciente y cita al enlazar la sesión. Crear índices para agenda por profesional e inicio, historial por paciente y fecha y unicidad parcial del intento confirmado. No borrar sesiones en cascada al inactivar pacientes. Eliminar la grabación sin borrar el registro de su eliminación.

La tabla comparativa del piloto se mantiene fuera de la base hasta resolver D08. No incluir nombres ni vincular públicamente códigos con personas.

## Implementación de la fase 6.6

Alembic 0009 implementa medicion e intento. La combinación de evaluación, movimiento, lado y repetición es única. Un índice parcial impide dos confirmaciones por medición. La autorización enlaza el intento con el acceso, modalidad y consentimiento. La confirmación registra el profesional y la fecha del servidor. La identificación del modelo usa su SHA-256. Se guardan las versiones del algoritmo y protocolo, formato, orientación, tiempo y recuentos.

El diagrama conceptual anterior prevé video e incidencia. En el esquema físico actual se usa un mapa JSONB de causas y recuentos por intento y se mantienen solo metadatos del video. No existe archivo de video para recuperar o eliminar en el servidor. [Flujo y estados](../computer-vision/measurements.md).

## Videoteca · Migración 0010

video_paciente enlaza paciente, profesional, referencia de consentimiento, movimiento y lado. archivo_video almacena una única copia por video en bytea. La API entrega las copias existentes a profesionales autenticados y las excluye del listado cuando se retiran. intento.video_id es opcional. Se conserva esa relación en los intentos de origen después del retiro. El respaldo clínico de backend/backup.py conserva metadatos e intentos y excluye el contenido de archivo_video.
