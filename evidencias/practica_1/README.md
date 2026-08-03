# Práctica 1 - Registro básico de accesos

En esta primera práctica hicimos el login y empezamos a guardar lo que pasa en
la aplicación. Se registra cuando alguien entra bien, cuando falla la
contraseña, cuando abre el panel y cuando cierra la sesión.

También probamos entrar directamente a `/panel` sin iniciar sesión. La página
manda al login y deja el intento anotado. Los eventos se guardan en dos lugares:
`logs/seguridad.log` y la tabla `eventos_seguridad` de SQLite.

Algo que cuidamos desde el principio fue no escribir contraseñas, cookies o
tokens en los logs.

## Para probarlo

```bash
source .venv/bin/activate
flask --app app run
```

Después se abre `http://127.0.0.1:5000/login`. La cuenta que usamos para las
pruebas fue `admin` con la contraseña `Admin123!`.

Para revisar lo guardado en la base se puede usar:

```sql
SELECT id, fecha_hora, usuario, evento, nivel, detalle
FROM eventos_seguridad
ORDER BY id;
```

## Capturas que dejamos

- `01_acceso_no_autorizado.png`: entrada al panel sin sesión.
- `02_login_fallido.png`: prueba con contraseña incorrecta.
- `03_login_exitoso.png`: sesión iniciada correctamente.
- `04_panel_restringido.png`: panel abierto con sesión.
- `05_cierre_sesion.png`: mensaje después de salir.
- `06_archivo_log.png`: eventos escritos en el archivo.
