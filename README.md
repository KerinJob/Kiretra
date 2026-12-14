# Kiretra

Aplicación web local para los fisioterapeutas de Kinesport Tarija. Vincula la atención de un paciente con mediciones 2D de flexión de codo y abducción de hombro para comparar sesiones.

**Kiretra 0.9.0 · Videos por paciente.** Desde Inicio pulsa **Subir video** o entra en [Videos](http://127.0.0.1:8000/#videos). Elige al paciente, selecciona el archivo y confirma que existe autorización para conservarlo. La videoteca permite reproducir, analizar y retirar cada toma. [Guía de uso](docs/manuals/fisioterapeuta.md) · [Instalación](docs/manuals/operacion.md) · [Validación de campo](docs/testing/campo.md).

Al actualizar desde 0.8.0, compila la interfaz con `npm.cmd --prefix frontend run build` y reinicia con `.\Start-Kiretra.ps1` para aplicar la migración 0010. La copia clínica de backend/backup.py excluye el contenido de los videos.

**Historial y evolución.** En [Pacientes](http://127.0.0.1:8000/#pacientes) abre una ficha y busca **Evolución angular**. Selecciona el movimiento, el lado y las sesiones. Si se ofrecen varios resultados, elige la repetición de cada sesión y pulsa **Comparar sesiones**. [Guía y pruebas de la fase 7](docs/sprints/sprint-07.md).

**Mediciones en la evaluación.** Selecciona movimiento, lado y repetición. Tras analizar la toma, pulsa **Seleccionar cuadro** y después **Confirmar y guardar**. En la evaluación abre **Mediciones** para revisar el resultado y los intentos. [Guía de registro](docs/computer-vision/measurements.md) y [pruebas de la fase 6.6](docs/sprints/sprint-06-6.md).

En una evaluación de una sesión abierta, pulsa **Capturar video**. Confirma el consentimiento y la supervisión antes de usar la cámara o importar un archivo MP4 o WebM. Se registran los intentos e incidencias. El video se procesa en memoria. [Guía de uso](docs/sprints/sprint-06-3.md) y [límites de captura](docs/computer-vision/capture-input.md).

El diagnóstico de visión para mantenimiento se ejecuta con `.\.venv\Scripts\python backend/vision_diagnostic.py`. La interfaz profesional muestra el flujo de trabajo del paciente.

En [Inicio](http://127.0.0.1:8000) selecciona **Ver guía** o abre **Guía de movimiento** en una evaluación. Pausa el GIF para revisar los puntos y el ángulo del ejemplo. Estas guías usan coordenadas sintéticas. Consulta [la fase 6.1](docs/sprints/sprint-06-1.md) y el [algoritmo](docs/computer-vision/angular-calculation.md).

Abre [Sesiones](http://127.0.0.1:8000/#sesiones) para consultar el historial, registrar observaciones y documentar una o varias evaluaciones durante la atención. Consulta la [guía del sprint 05](docs/sprints/sprint-05.md).

Desde [Agenda](http://127.0.0.1:8000/#agenda) puedes programar, reprogramar, cancelar y atender con o sin cita. Consulta la [guía del sprint 04](docs/sprints/sprint-04.md).

Desde [Pacientes](http://127.0.0.1:8000/#pacientes) se puede buscar, registrar y editar fichas, asignar responsable e inactivar o reactivar registros. Consultar la [guía del sprint 03](docs/sprints/sprint-03.md). Usar solo datos ficticios.

## Iniciar en Windows

Usar PowerShell 7.4 o superior, Python 3.11 con el lanzador py, Node 24 con npm y PostgreSQL 17 con initdb y pg_ctl en PATH y la extensión btree_gist disponible. Desde la raíz del proyecto, solo durante la instalación o al actualizar dependencias, ejecutar con Internet:

```powershell
.\Start-Kiretra.ps1 -Setup
```

La instalación prepara el modelo y la imagen de prueba de MediaPipe en %LOCALAPPDATA%\Kiretra, con comprobación SHA-256. Para actualizar desde 0.6.2 utilizar -Setup porque se ha añadido PyAV para la decodificación en memoria.

En el equipo ya preparado, ejecutar:

```powershell
.\Start-Kiretra.ps1
```

Abrir [Kiretra local](http://127.0.0.1:8000) o consultar [la API](http://127.0.0.1:8000/api/health). Ctrl+C detiene la API. Para detener también la base usar `.\.venv\Scripts\python backend/local_db.py stop`. Las credenciales, el modelo y el clúster de desarrollo quedan en %LOCALAPPDATA%\Kiretra. No compartir esa carpeta. Si el puerto 55432 está ocupado, revisar el conflicto sin detener otros servicios. Consultar postgres.log en esa carpeta para fallos de arranque.

## Acceso de fisioterapeutas

Con la base iniciada, usar otra terminal PowerShell en la raíz. El responsable local crea una cuenta por profesional. Sustituir el usuario y nombre del ejemplo. La consola pide la contraseña dos veces sin mostrarla (12 a 128 caracteres). Los usuarios admiten de 3 a 48 letras sin tilde, números, puntos, guiones y guiones bajos.

```powershell
.\.venv\Scripts\python backend/accounts.py crear ana --nombre "Ana Ejemplo"
```

Para restablecer la contraseña, desactivar o reactivar, elegir el comando correspondiente:

```powershell
.\.venv\Scripts\python backend/accounts.py clave ana
.\.venv\Scripts\python backend/accounts.py desactivar ana
.\.venv\Scripts\python backend/accounts.py activar ana
```

En la PC original de desarrollo se preparó una cuenta ficticia `demo`. Para copiar su clave al portapapeles ejecutar `.\Copiar-ClaveDemo.ps1` con el mismo usuario de Windows. El secreto está cifrado fuera del proyecto. El script solo lo copia, no lo actualiza si cambias la contraseña. No hay cuentas predeterminadas en instalaciones nuevas. Desactivar la cuenta de demostración antes de utilizar datos reales.

Ver [flujo y pruebas del sprint 02](docs/sprints/sprint-02.md).

## Desarrollo y pruebas

Con la base iniciada, ejecutar desde la raíz:

```powershell
.\.venv\Scripts\python -m pytest backend -q
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend test
.\.venv\Scripts\python backend/vision_check.py
```

Playwright utiliza Edge instalado y levanta una API temporal en 8011. Para edición en vivo, mantener la API en 8000 y usar `npm.cmd --prefix frontend run dev` en otra terminal. Consultar [el sprint 01](docs/sprints/sprint-01.md) para la inferencia positiva y resultados.

## Recorrido previsto

Buscar paciente → abrir cita o atender directamente → registrar sesión y evaluación → grabar o cargar una toma supervisada → revisar el fotograma y confirmar el ángulo → comparar sesiones del mismo movimiento y lado.

## Guía de lectura

- [Estado y siguiente tarea](docs/PROJECT_STATUS.md) · [Plan por fases](docs/ROADMAP.md) · [Fase 0](docs/sprints/sprint-00.md)
- [Contexto](docs/PROJECT_CONTEXT.md) · [Decisiones](docs/DECISIONS.md) · [Requisitos e historias](docs/requirements/specification.md)
- [Arquitectura y secuencia](docs/architecture/architecture.md) · [Modelo y diccionario](docs/architecture/database.md)
- [Interfaz y ficha provisional](docs/design/design-system.md) · [Protocolo de captura y cálculo](docs/computer-vision/capture-protocol.md)
- [Pruebas y piloto](docs/testing/test-plan.md) · [Historial de cambios](CHANGELOG.md)

## Desarrollo

Consulta [AGENTS.md](AGENTS.md) antes de contribuir. Trabaja con datos sintéticos. El repositorio es público. Guarda videos, registros, credenciales, respaldos y consentimientos fuera del proyecto y de las carpetas sincronizadas.
