# Fase 6.3 · Cámara e importación local

Versión 0.6.3 del 13 de diciembre de 2026. Requisito RF06 y prueba F05. RF11 y F06 tienen cobertura parcial hasta que haya mediciones y conservación de clips del piloto.

## Probar la captura

1. Iniciar atención en Agenda con una ficha ficticia. Guardar una evaluación.
2. Pulsar **Capturar video**, elegir movimiento y lado. Se puede consultar la guía sin encender la cámara.
3. Registrar la referencia del consentimiento y confirmar la supervisión. Para el recorrido de prueba usar datos sintéticos y un código de prueba.
4. Elegir **Usar cámara → Grabar → Detener** o **Importar video**. Revisar la toma, el giro y el espejo antes de procesar.
5. Pulsar **Analizar toma**. Revisar cantidad de cuadros válidos, tamaño, duración e incidencias. Si faltan referencias o no hay lectura, descartar y repetir. Al cerrar se libera la vista previa.

## Verificaciones

- Alembic 0007 registra la autorización por evaluación, movimiento, lado, acceso y versión de sesión. Se rechazan las declaraciones incompletas, sesiones cerradas, referencias inválidas, versiones obsoletas y reutilización desde otro inicio de sesión.
- PyAV 18.1.1 decodifica en memoria MP4/H.264 y WebM/VP8 o VP9. Los ensayos de backend incluyeron MP4/H.264 y WebM/VP8, límites, archivo vacío, contenido incompatible, duración excesiva, resolución inválida, ausencia de persona y giro de 90°.
- Edge automatizado simuló una denegación de cámara y luego entregó un MediaStream de un lienzo animado al MediaRecorder real del navegador. Se comprobó liberación de la pista, vista móvil de 375 px, archivo corrupto, importación MP4 con referencia pública, grabación sin persona, repetición y ocultación de la acción al finalizar.
- La muestra MP4 produjo cuatro lecturas de cuatro. El video sintético sin cuerpo dio cero cuadros válidos y un aviso para repetir. La cámara física y el material de pacientes no se usaron. Falta probar el hardware del centro y ajustar límites.
- La vista no revela ángulos ni los guarda. I-01, I-02 y F06 requieren verificaciones adicionales en las etapas de persistencia y validación.

[Contrato, alcances y límites](../computer-vision/capture-input.md)
Resultado final de desarrollo: 44 pruebas de backend y 6 recorridos de Edge aprobados. La compilación TypeScript y Vite finalizó correctamente y pip check no encontró conflictos.
