# Sprint 02 · Autenticación y navegación

**Entrega 0.2.0 del 12 de diciembre de 2026.** RF01 y F01 cubiertos en entorno local. RNF02 tiene cobertura parcial hasta incorporar archivos de evaluación y sus permisos.

## Flujo

El responsable de la instalación crea cuentas desde la consola local. La interfaz solicita usuario y contraseña. Al entrar, el panel recupera el catálogo real, el nombre del profesional y la fecha en America/La_Paz. El menú muestra Inicio, Mi perfil, Estado del sistema y Cerrar sesión. Las acciones de pacientes, agenda y evaluación pertenecen a los siguientes incrementos.

| Ruta | Acceso | Resultado |
|---|---|---|
| GET /api/health | Público local | Disponibilidad sin catálogo ni datos personales |
| POST /api/login | Público local con control de origen | Recibe usuario y clave. Devuelve perfil y cookie o error genérico |
| GET /api/me | Sesión activa | Usuario y nombre del fisioterapeuta |
| GET /api/movimientos | Sesión activa | Catálogo de movimiento y plano |
| POST /api/logout | Control de origen | Revoca el acceso presentado y elimina la cookie |

## Decisiones de implementación

- Alembic 0002 crea fisioterapeuta y acceso. Contraseña con Argon2id. Identificador de sesión aleatorio de 32 bytes y solo su resumen SHA-256 en base. Sesiones de ocho horas desde el ingreso. Cambio de clave y desactivación revocan todas las sesiones de la cuenta.
- Cookie HttpOnly y SameSite Strict, Secure bajo HTTPS. Despliegue actual por HTTP exclusivamente en loopback. Escrituras con cabecera X-Kiretra y comprobación de Origin si existe. Servidor sin CORS abierto. Respuestas de API sin caché. Dos verificaciones de clave simultáneas por proceso como máximo.
- El servidor comprueba la sesión en cada ruta privada. La interfaz revisa al recuperar el foco y cada minuto. La aplicación local es de desarrollo. Antes de uso clínico revisar endurecimiento del equipo, control de intentos repetidos, políticas de acceso y conservación.

Referencias de diseño: [gestión de sesiones](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html), [protección CSRF](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) y [almacenamiento de contraseñas](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) de OWASP.

## Evidencia

| Prueba | Resultado observado |
|---|---|
| Alembic current y pip check | Revisión 0002 y dependencias sin conflictos |
| Pytest en PostgreSQL de desarrollo | Cinco pruebas aprobadas. Incluyen fallo de base, credenciales inválidas, cookie, almacenamiento de resúmenes, cierre y reutilización, vencimiento, desactivación, reactivación, cambio de clave, origen y validación |
| TypeScript y Vite | Compilación 0.2.0 correcta |
| Playwright en Edge | Un recorrido aprobado. Ruta privada, rechazo inicial, ingreso, catálogo, perfil tras recarga, interrupción simulada y recuperación, menú móvil y cierre a 375 px |
| Verificación de la instancia en 8000 | Inicio, panel y cierre desde Edge con cuenta ficticia. Revisión visual de ambas pantallas |

Las pruebas automatizadas crean y eliminan cuentas ficticias por UUID. No se realizaron pruebas con pacientes ni aceptación con los profesionales.
