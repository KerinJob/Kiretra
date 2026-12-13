# Sprint 03 · Directorio compartido

**Versión 0.3.0 · 13 de diciembre de 2026.** Requisito RF02 y prueba F02 en entorno local. La ficha inicial es provisional hasta contrastarla con el formato de Kinesport.

## Recorrido

1. Desde Inicio o Pacientes buscar por código, nombre o documento. Elegir estado y profesional. El directorio abre con pacientes activos de todo el equipo y devuelve hasta diez filas por página, comenzando por las actualizadas recientemente.
2. Elegir Nuevo paciente. Ingresar nombres y apellidos y revisar el responsable. Se propone al profesional conectado. Documento, nacimiento, teléfono y antecedentes generales son opcionales.
3. Si ya existe el mismo nombre, revisar el código indicado. Cancelar y buscar la ficha anterior o confirmar si es un homónimo. Un documento repetido sigue bloqueado, incluso para inactivos.
4. Desde la ficha se puede editar, cambiar de responsable o inactivar con confirmación. Para reactivar una ficha elegir Inactivos y abrirla. Ambas acciones mantienen UUID, código y datos.
5. Si otro profesional actualizó la versión leída, el servidor devuelve conflicto. Reabrir la ficha y revisar los cambios antes de guardar de nuevo.

## Contrato de la API

Todas las rutas requieren una cuenta activa mediante require_profile. Las escrituras y la búsqueda POST aplican el control de origen del sprint 02. Las búsquedas viajan en el cuerpo para evitar nombres o documentos en la URL.

| Método y ruta | Comportamiento |
|---|---|
| GET /api/pacientes/responsables | Profesionales activos para asignación |
| POST /api/pacientes/buscar | texto, activo (nulo para todos), responsable_id opcional y pagina. Devuelve total y resúmenes sin nacimiento, teléfono ni antecedentes |
| POST /api/pacientes | Crea una ficha con código automático. Devuelve 201 |
| GET /api/pacientes/{id} | Ficha completa compartida por todos los fisioterapeutas activos |
| PUT /api/pacientes/{id} | Reemplaza los datos editables con la versión leída |
| PATCH /api/pacientes/{id}/estado | Cambia activo y requiere versión |

El código K- seguido de un número se genera con una secuencia de PostgreSQL. Puede haber saltos por pruebas o transacciones rechazadas. El identificador estable para futuras relaciones es el UUID. La migración 0003 incorpora el directorio y 0004 añade antecedentes generales. No existe eliminación desde la API.

## Pruebas de desarrollo

| Comprobación | Evidencia |
|---|---|
| F02 entre profesionales | Dos cuentas sintéticas leen la misma ficha. Reasignación, conflicto de versión, edición, inactivación y reactivación |
| Integridad | Documento normalizado único incluso para inactivos, homónimo confirmado, datos opcionales, fecha futura y responsable inactivo |
| Privacidad | Búsqueda sin sesión rechazada. Los antecedentes y datos de contacto se omiten en los resultados de búsqueda |
| Interfaz | Edge en escritorio y a 375 px. Alta, edición, búsqueda sin tildes, advertencia de coincidencia, filtros y reactivación |

La conservación se comprobó sobre la ficha y sus antecedentes. El historial de citas, sesiones y mediciones se comprobará cuando existan esas entidades. Las pruebas de desarrollo no equivalen a la aceptación por los tres profesionales.
