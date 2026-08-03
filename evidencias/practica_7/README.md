# Práctica 7 - Niveles de severidad

Para esta práctica revisamos los eventos que ya teníamos y les dimos un uso
claro a los cuatro niveles del documento.

- `DEBUG`: datos técnicos que ayudan durante una revisión.
- `INFO`: acciones normales, por ejemplo un login correcto.
- `WARNING`: algo fuera de lo normal, como un acceso denegado.
- `ERROR`: un fallo que no dejó terminar una solicitud.

Agregamos un evento `DEBUG` cuando se muestra el formulario de login y un
manejador de error 500 que registra `ERROR_INTERNO_APLICACION`. La página de
error no enseña la excepción ni la traza; solo avisa que el incidente quedó
registrado. Antes de guardar el error se deshace cualquier transacción que haya
quedado pendiente.

Para tener una muestra sencilla también dejamos este comando:

```bash
flask --app app demo-log-levels
```

Genera un evento controlado de cada nivel. No simula usuarios ni contraseñas,
solo sirve para comprobar el formato.

## Cómo lo revisamos

Probamos el formulario de login, un error controlado y el comando anterior.
Después consultamos SQLite y el archivo `logs/seguridad.log`. Los cuatro niveles
aparecieron en ambos lugares y la pantalla 500 no mostró información interna.

Las evidencias son `01_reporte_cuatro_niveles.png` y
`02_log_clasificado.png`. También dejamos el fragmento original en
`log_clasificado_evidencia.log` para que no dependa solamente de la imagen.
