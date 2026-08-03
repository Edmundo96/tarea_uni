# Práctica 5 - Roles y permisos

Aquí separamos la aplicación en tres roles: administrador, usuario e invitado.
Cada zona tiene permisos diferentes y el sistema vuelve a consultar el rol en
la base antes de dejar pasar, en lugar de confiar solamente en la sesión.

Las cuentas de prueba son:

- `admin` / `Admin123!` - administrador.
- `usuario_demo` / `Usuario123!` - usuario normal.
- `invitado_demo` / `Invitado123!` - invitado.

Las contraseñas anteriores son solo para ejecutar la práctica. En la base están
guardadas como hashes.

El administrador entra a las tres zonas, el usuario entra a la zona de usuario
y de invitado, y el invitado solamente a su propia zona. Si no hay sesión, la
aplicación manda al login. Si hay sesión pero falta el rol, responde con 403.

Cada resultado deja un evento `ACCESO_AUTORIZADO_ROL`,
`ACCESO_DENEGADO_ROL` o `ACCESO_NO_AUTORIZADO`. En el detalle quedan la ruta,
el rol actual, los roles requeridos y la IP.

## Reporte y consulta

El reporte está en `http://127.0.0.1:5000/reporte-accesos`.

```sql
SELECT fecha_hora, usuario, evento, nivel, detalle
FROM eventos_seguridad
WHERE evento IN ('ACCESO_AUTORIZADO_ROL',
                 'ACCESO_DENEGADO_ROL',
                 'ACCESO_NO_AUTORIZADO')
ORDER BY id DESC;
```

Las siete capturas de la carpeta muestran accesos permitidos y rechazados con
las tres cuentas, además del reporte y su parte correspondiente en el log.
