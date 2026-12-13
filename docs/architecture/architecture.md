# Arquitectura local

Monolito modular con API REST. Una instalación en la PC del centro y acceso por navegador local. El código de visión recibe fotogramas y devuelve detecciones y resultados sin conocer datos personales ni operar sobre PostgreSQL.

```mermaid
flowchart LR
    UI[React y TypeScript] -->|HTTP local| API[FastAPI]
    API --> AUTH[Autenticación]
    API --> CL[Pacientes, agenda y sesiones]
    API --> EV[Evaluaciones y mediciones]
    EV --> CV[OpenCV, MediaPipe y NumPy]
    EV --> FS[Almacén privado local]
    AUTH --> DB[(PostgreSQL)]
    CL --> DB
    EV --> DB
```

## Componentes propuestos

- frontend/ con Vite, Tailwind, shadcn/ui, Lucide, React Router, TanStack Query, React Hook Form, Zod y Recharts. Servir interfaz y API bajo el mismo origen en la instalación final.
- backend/ con FastAPI, Pydantic, SQLAlchemy y Alembic. Separar rutas, casos de uso, persistencia y adaptadores de video. Usar sesiones revocables con cookies HttpOnly y SameSite, protección CSRF y Secure bajo HTTPS.
- infrastructure/ para configuración local y alternativa con Docker Compose. Solo una instancia PostgreSQL por entorno. No tocar bases preexistentes del equipo.
- La cámara depende del permiso del navegador. Usar localhost, ofrecer vista previa y liberar la cámara al detener o cancelar. Si se deniega el permiso, ofrecer archivo. Consultar [MDN sobre getUserMedia](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia).
- Validar tamaño, duración, tipo real y decodificación antes de procesar. Fijar límites al probar el equipo. Usar identificadores opacos y rutas fuera del directorio web y de OneDrive. Descargar el modelo durante la instalación y conservar versión y suma de comprobación.

## Secuencia UML de revisión y registro

```mermaid
sequenceDiagram
    actor F as Fisioterapeuta
    participant W as Interfaz
    participant A as API
    participant V as Visión
    participant D as PostgreSQL
    F->>W: Selecciona sesión, movimiento, lado y toma
    W->>A: Envía video y contexto
    A->>D: Verifica permisos y abre intento
    A->>V: Procesa video local
    V-->>A: Candidatos o causa de fallo
    alt Sin lectura válida
        A->>D: Registra incidencia y valor nulo
        A-->>W: Ofrece nueva toma
    else Hay candidatos
        A-->>W: Muestra propuesta y segmentos
        F->>W: Revisa y confirma fotograma
        W->>A: Identifica intento y fotograma
        A->>D: Confirma valor calculado en transacción
        A-->>W: Devuelve medición del historial
    end
```

Evitar transacciones abiertas durante el análisis. Si se interrumpe, marcar el intento fallido y limpiar temporales. Verificar de nuevo la autorización al confirmar. En el piloto externo, anotar la referencia antes de iniciar el análisis.
