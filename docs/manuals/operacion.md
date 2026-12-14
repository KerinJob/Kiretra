# Instalación y recuperación · Kiretra 0.9.0

## Instalación en Windows

Usa una cuenta de Windows con acceso restringido. Guarda el código en una carpeta local. Mantén la base, los respaldos y los formularios completados fuera del proyecto y de OneDrive. Ejecuta los comandos en PowerShell 7.4 o superior, desde la raíz de AppKiretra. El lanzador espera Python 3.11 con py, Node 24, npm y las herramientas de PostgreSQL 17 con btree_gist. Edge es necesario para los recorridos automatizados.

```powershell
$PSVersionTable.PSVersion
py -3.11 --version
node --version
npm.cmd --version
Get-Command initdb,pg_ctl,pg_dump,pg_restore,psql
.\Start-Kiretra.ps1 -Setup
```

La primera preparación requiere Internet. Crea el entorno de Python, instala las dependencias fijadas, compila la interfaz, prepara la referencia y el modelo, inicia PostgreSQL en 127.0.0.1:55432, aplica Alembic e inicia la API en 127.0.0.1:8000. La versión esperada del esquema es 0010. Si un puerto está ocupado, identifica el servicio antes de intervenir.

En otra terminal comprueba estos comandos con la API iniciada.

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
.\.venv\Scripts\python -m pip check
.\.venv\Scripts\python backend/accounts.py crear usuario --nombre "Nombre del profesional"
```

Espera status ok. Crea una cuenta por profesional y sigue las [instrucciones de administración](../../README.md#acceso-de-fisioterapeutas). En instalaciones nuevas no hay usuarios predefinidos. Desactiva la cuenta demo si existe antes de un uso real. Nunca compartas las claves o los archivos .secret.

## Operación diaria y actualización

- Inicia con `.\Start-Kiretra.ps1`. Abre Inicio. Para diagnóstico técnico utiliza `.\.venv\Scripts\python backend/vision_diagnostic.py`. Ctrl+C en la terminal detiene la API. Para detener el clúster dedicado sin otras tareas activas usa `.\.venv\Scripts\python backend/local_db.py stop`.
- El directorio local es `%LOCALAPPDATA%\Kiretra`. Usa el mismo usuario y entorno de Windows para operar el sistema. Si Windows redirige carpetas, consulta la ruta efectiva con `.\.venv\Scripts\python -c "from pathlib import Path;import os;print((Path(os.environ['LOCALAPPDATA'])/'Kiretra').resolve())"`.
- Ante fallos de arranque revisa postgres.log localmente y verifica que las rutas y puertos correspondan a este equipo. Si faltan credenciales, conserva el directorio existente para recuperación. No reinicialices sobre él.
- Antes de actualizar, finaliza las operaciones, detén la API y deja PostgreSQL iniciado. Crea una copia y comprueba su recuperación. Aplica el código de la versión elegida, usa -Setup si cambiaron dependencias o recursos y recompila la interfaz con `npm.cmd --prefix frontend run build`. Inicia la API y verifica el esquema, las fichas y el diagnóstico visual.

## Ensayo de recuperación

```powershell
.\.venv\Scripts\python -X utf8 backend/backup.py ensayar
```

Requiere el clúster local iniciado. Crea dos bases nuevas con identificadores aleatorios. Migra la primera desde cero, inserta datos ficticios, genera una copia, comprueba el rechazo de una alteración y restaura en la segunda. Compara conteos, secuencia, revisión y enlaces de los intentos. Revoca accesos restaurados y retira ambas bases y el archivo temporal. Si se interrumpe el proceso abruptamente, comprueba con el administrador si quedaron recursos del ensayo.

## Copia operativa y recuperación separada

Ejecutar solo con autorización para tratar los datos de esa instalación. La copia contiene datos personales y hashes de credenciales. El formato de PostgreSQL no proporciona cifrado. Restringe el acceso y utiliza un destino cifrado autorizado, separado del equipo. La copia en el mismo disco no cubre la pérdida del dispositivo.

```powershell
.\.venv\Scripts\python -X utf8 backend/backup.py crear
```

El respaldo excluye las filas de archivo_video. Se conservan las referencias y las mediciones. Tras restaurar, los videos sin archivo quedan fuera de la videoteca. No uses este respaldo para recuperar grabaciones. Los videos autorizados están en PostgreSQL local, con acceso desde la ficha por los profesionales autenticados. Eliminar en la aplicación retira la copia accesible y conserva fecha y autor del retiro. No garantiza borrado forense de disco, copias del sistema ni cachés de sesiones ya abiertas.

El comando imprime la ruta del archivo .dump en la carpeta local respaldos. Conserva juntos el .dump y el .sha256 de igual nombre, la versión de Kiretra y la fecha. El resumen sirve para comprobar integridad accidental. Utiliza únicamente copias de procedencia verificada. Custodia por separado los archivos externos del piloto según su autorización.

Para recuperar, prepara el clúster y las herramientas de la instalación. Sustituye la ruta del ejemplo por el archivo autorizado.

```powershell
.\.venv\Scripts\python -X utf8 backend/backup.py restaurar "D:\Copias\identificador.dump"
```

Se valida la suma, se restaura en una nueva base kiretra_rec_… y se revocan los accesos de esa copia. Anota el nombre impreso. La aplicación continúa conectada a kiretra. Antes de cualquier cambio, verifica en la base recuperada el esquema, conteos, identificadores, consentimientos, intentos y ángulos frente al registro del respaldo. Una restauración operativa requiere que el administrador planifique el cambio con el servicio detenido, conserve la base anterior y valide el acceso y el historial tras el cambio. El comando no hace el reemplazo. Registra la custodia y retiro de las copias de prueba.
