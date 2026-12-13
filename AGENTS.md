# Instrucciones para trabajar en Kiretra

1. Lee docs/PROJECT_STATUS.md y la fase activa en docs/ROADMAP.md. Abre solo la especificación, decisiones y código de la tarea. Para recuperar contexto usa docs/PROJECT_CONTEXT.md. El README enlaza los documentos.
2. Define qué requisito y qué prueba cubre el cambio. Trabaja en incrementos pequeños. Conserva el trabajo del usuario. Consulta antes de ampliar el alcance, cambiar de stack, publicar datos sensibles o ejecutar operaciones destructivas. Nunca publiques información asistencial.
3. Mantén React y TypeScript en frontend, Python y FastAPI en backend, PostgreSQL con migraciones Alembic y visión 2D aislada con MediaPipe, OpenCV y NumPy. Interfaz y documentación en español. Tipos explícitos, validación en servidor y pruebas para reglas de negocio.
4. Solo fisioterapeutas en la aplicación. Pacientes compartidos. Distingue responsable, profesional programado y profesional que atiende. Permite atención espontánea. Nunca conviertas una lectura ausente en cero ni sobrescribas un intento.
5. Usa datos ficticios. No agregues documentos fuente, videos, información personal, volcados ni secretos a Git. Revisa el diff preparado y los archivos ignorados. La carpeta de trabajo está sincronizada con OneDrive. Mantén datos reales fuera de ella.
6. Ejecuta y documenta las verificaciones pertinentes. Diferencia pruebas propuestas, ejecutadas y fallidas. Actualiza estado, siguiente paso, sprint y cambios. Registra decisiones nuevas en docs/DECISIONS.md.
7. Para funcionalidades usa ramas breves y commits descriptivos. Publica el avance autorizado en KerinJob/Kiretra y comprueba el SHA remoto. No fuerces pushes. Si falla la publicación, informa del commit pendiente.
