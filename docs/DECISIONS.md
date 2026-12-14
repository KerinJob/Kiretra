# Decisiones al 12 de diciembre de 2026

| ID | Estado | Decisión y motivo |
|---|---|---|
| D01 | Acordada | Nombre Kiretra, interfaz verde y logo sustituible. Carpeta AppKiretra. |
| D02 | Acordada | Una PC local. React con TypeScript, Python con FastAPI, PostgreSQL y MediaPipe preentrenado. |
| D03 | Acordada | Solo fisioterapeutas con cuentas individuales. Historial compartido para favorecer continuidad. |
| D04 | Acordada | Se permiten sustituciones y sesiones sin cita. Conservar las identidades del responsable y de quien atendió. |
| D05 | Acordada | Cámara local y carga de videos, con propuesta automática revisable antes de guardar. |
| D06 | Provisional | Agenda común filtrable por profesional. Bloquear solapes del profesional y del paciente, sujeto a comprobar cómo gestiona el centro atenciones simultáneas. |
| D07 | Provisional | Ficha general mínima hasta poder contrastarla con una ficha en blanco del centro. |
| D08 | Provisional | Registrar el piloto en una ficha externa restringida. El investigador autorizado puede anotar la referencia sin tener cuenta clínica. Sigue abierta la decisión de integrarla. |
| D09 | Provisional | Parámetros de captura y reglas de selección sujetos a prueba local antes de fijar el protocolo. |
| D10 | Acordada | Versionar documentación y código en KerinJob/Kiretra. Excluir datos privados del repositorio público. |
| D11 | Implementada | Alta inicial de cuentas mediante comando local del responsable de instalación. Evita registro público y roles adicionales. |
| D12 | Implementada | PostgreSQL 17 aislado en 127.0.0.1 puerto 55432 y almacenamiento fuera de OneDrive. Docker opcional a futuro. |
| D13 | Implementada | FastAPI sirve la compilación de Vite desde el mismo origen. La inferencia de prueba se ejecuta por separado. |
| D14 | Implementada | Sesiones revocables de ocho horas. Catálogo y perfil privados, estado técnico mínimo público local. |
| D15 | Implementada | Navegación limitada a módulos funcionales. Añadir los accesos restantes conforme se completen. |
| D16 | Implementada | Pacientes compartidos con código permanente, control de versión e inactivación reversible. La búsqueda usa POST para mantener nombres y documentos fuera de la URL. |
| D17 | Provisional | Antecedentes generales opcionales solo en la ficha detallada. Las observaciones y el diagnóstico de cada evaluación quedan para la fase 5. |
| D18 | Implementada provisionalmente | D06 se aplica con rangos semiabiertos de PostgreSQL y btree_gist. La disponibilidad refleja reservas registradas. No se presuponen horarios de apertura. |
| D19 | Implementada | Se abre una sesión por paciente y profesional efectivo a la vez. La atención directa no crea una cita. La sustitución conserva al responsable y al profesional programado. |
| D20 | Implementada | El equipo puede documentar una sesión abierta. Se conserva el profesional efectivo de la atención y se identifica por separado al autor y al último editor de la evaluación. |
| D21 | Implementada | El cierre deja las observaciones y evaluaciones en modo de consulta. No se implementa reapertura ni eliminación. Los antecedentes actuales del paciente se distinguen de los anotados en cada evaluación. |
| D22 | Implementada | La fase 6.1 usa geometría independiente del modelo y no almacena mediciones. Los umbrales y la convención clínica son provisionales hasta el piloto. |
| D23 | Implementada | Los GIF originales usan puntos sintéticos del lado derecho. El visor local permite pausar y consultar grados sin registrar datos en la ficha. |
| D24 | Implementada | El detector se reinicia por clip y busca hasta dos poses para rechazar cuadros ambiguos. Las puntuaciones ausentes impiden el cálculo afectado. |
| D25 | Implementada | Se separan la marca original y el reloj creciente de inferencia. El diagnóstico web solo utiliza recursos fijos verificados localmente. |
| D26 | Implementada | La constancia de consentimiento queda en PostgreSQL. Su vigencia operativa es de 15 minutos para la misma evaluación, acceso, versión, movimiento y lado. |
| D27 | Provisional | PyAV decodifica en memoria la toma recibida. Se limitan peso, duración, resolución y cantidad de cuadros. La conservación del material del piloto se tratará al integrar las mediciones. |
| D28 | Implementada | La API devuelve solo los puntos del lado y movimiento elegidos por cuadro válido. Se usa el tiempo de presentación y no se interpolan lecturas. |
| D29 | Implementada | La autorización determina la modalidad. En piloto se requiere declaración por toma de la anotación manual en la ficha externa. Las autorizaciones previas solo permiten el resumen. |
| D30 | Provisional | [Selección](computer-vision/frame-selection.md) en ventanas de al menos 500 ms. Usar amplitud angular y cuadro real más próximo a la mediana. Validar umbrales antes del piloto. |
| D31 | Implementada | La confirmación en 6.5 verifica un comprobante por cuadro y autorización con clave efímera del proceso. Solo se conserva en pantalla. |
| D32 | Implementada | Un intento por análisis habitual o piloto recibido. Se exige motivo para reintentar la misma repetición. Confirmación única y atómica con comprobante por intento. Sustituye la confirmación temporal de D31. |
| D33 | Implementada | Metadatos e incidencias agregadas por causa en el intento. El video y la trayectoria permanecen en memoria. La referencia del goniómetro sigue en la ficha externa. |
| D34 | Implementada | El inicio de la sesión define el orden temporal. Se muestran primero las sesiones extremas compatibles. El profesional puede cambiar ambas y debe elegir entre lecturas múltiples. |
| D35 | Implementada | Calcular la variación en el servidor con valores originales y redondear a una décima al presentar. Usar barras de 0 a 180 grados y una tabla accesible. El signo expresa solo la dirección del cambio. |
| D36 | Implementada | La copia se recupera en una base nueva con los accesos revocados. La aplicación no cambia automáticamente de base. RNF07 utiliza dos bases efímeras y un conjunto ficticio. |
| D37 | Implementada | Las fichas de campo externas se generan bajo el perfil local. El resumen conserva una fila por repetición prevista y el número de intentos. Solo calcula diferencia absoluta con ambas lecturas en la misma posición. |
| D38 | Pendiente de campo | Distinguir evidencia técnica, aceptación por profesionales y piloto. La verificación local de F06 se completa en el centro con el control de archivos externos. |
| D39 | Implementada | Videoteca optativa en la ficha con autorización específica, sin requerir atención para subir. El análisis temporal de la evaluación sigue separado. La gestión técnica queda fuera de la navegación profesional. |
| D40 | Implementada | La copia sin pista de audio se almacena en PostgreSQL local. La retirada conserva el registro del acto y las mediciones. El respaldo de Kiretra excluye el contenido de archivo_video para evitar recuperar grabaciones retiradas. |
