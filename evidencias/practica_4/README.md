# Práctica 4 - Cambios en los perfiles

En esta práctica agregamos la pantalla `/perfil`, donde cada usuario puede
cambiar su nombre, correo y teléfono. La idea fue que cualquier modificación
quedara anotada y no solamente guardar el último valor.

Por cada campo cambiado se guarda quién hizo el cambio, a qué usuario afectó,
la fecha, el valor anterior, el nuevo y la IP. Todo se hace en una sola
transacción: si algo falla, tampoco queda una auditoría incompleta.

El formulario valida los datos y tiene protección CSRF. Las contraseñas no se
pueden editar desde ahí y tampoco forman parte de la bitácora.

## Dónde se revisa

El administrador puede abrir `http://127.0.0.1:5000/auditoria`. Los usuarios e
invitados reciben un 403.

La consulta equivalente es:

```sql
SELECT fecha_hora, usuario_actor, usuario_afectado,
       campo_modificado, valor_anterior, valor_nuevo, direccion_ip
FROM auditoria_cambios
ORDER BY id DESC;
```

Probamos cambios individuales, los tres campos al mismo tiempo, datos
incorrectos, un formulario sin cambios y un token CSRF inválido.

## Capturas

- `01_perfil_editable.png`: perfil de un usuario.
- `02_usuario_sin_permiso.png`: rechazo al intentar ver la bitácora.
- `03_bitacora_admin.png`: cambios vistos por el administrador.
- `04_log_actualizacion.png`: evento general escrito sin datos personales.
