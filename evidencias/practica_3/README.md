# Práctica 3 - Datos que no deben ir en un log

Esta parte fue más de comparación. Preparamos un ejemplo de log inseguro y otro
seguro para ver claramente por qué no se deben guardar contraseñas, tokens,
cookies ni encabezados de autorización tal como llegan.

El archivo `log_inseguro_ejemplo.log` usa datos inventados y solamente sirve
para el documento. La aplicación nunca lo carga. En
`log_seguro_ejemplo.log` se ve el mismo caso, pero con `[REDACTADO]` en los
valores sensibles.

También mandamos un evento de prueba por el sistema real y comprobamos que los
secretos no llegaron ni a `logs/seguridad.log` ni a `eventos_seguridad`.

## Archivos de esta práctica

- `comparativo_logs.pdf`: documento final para entregar.
- `comparativo_logs.md`: versión que se puede editar.
- `comparativo_logs.html`: versión usada para preparar el PDF.
- `01_comparacion_logs.png`: comparación completa.
- `02_log_seguro.png`: acercamiento al ejemplo ya protegido.

Con esto quedó más fácil distinguir qué información ayuda a investigar un
evento y qué información solamente crea un riesgo si se guarda.
