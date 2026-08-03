# Práctica 3: Protección de información sensible en los logs

## Objetivo

Comparar un registro inseguro que expone contraseñas, tokens y cookies con
otro registro donde esos valores están ocultos.

> Todos los valores del ejemplo inseguro son ficticios y no corresponden a
> cuentas, sesiones o credenciales reales. El ejemplo no está conectado a la
> aplicación.

## Comparación

| Dato | Log inseguro | Riesgo | Log seguro |
|---|---|---|---|
| Contraseña | Se guarda completa | Permite tomar el control de la cuenta | Se omite o se sustituye por `[REDACTADO]` |
| Token | Se guarda completo | Permite suplantar una sesión o consumir una API | Se sustituye por `[REDACTADO]` |
| Cookie | Se guarda completa | Puede permitir el secuestro de sesión | Se sustituye por `[REDACTADO]` |

### Ejemplo inseguro

```text
2026-08-02 10:00:00 | WARNING | usuario=usuario_demo | evento=LOGIN_FALLIDO | password=CLAVE_FICTICIA_NO_REAL | token=TOKEN_FICTICIO_NO_REAL | cookie=COOKIE_FICTICIA_NO_REAL
```

Este registro expone datos que podrían reutilizarse para acceder a una cuenta.
También aumenta el impacto de una filtración, una copia de respaldo insegura o
un acceso administrativo indebido.

### Ejemplo seguro

```text
2026-08-02 10:00:00 | WARNING | usuario=usuario_demo | evento=LOGIN_FALLIDO | detalle=Credenciales inválidas | password=[REDACTADO] | token=[REDACTADO] | cookie=[REDACTADO]
```

El evento conserva la información necesaria para auditoría sin revelar los
valores sensibles.

## Protección implementada

La aplicación aplica dos capas de protección:

1. Los controladores no envían contraseñas, tokens o cookies al registrador.
2. `redact_sensitive_data()` detecta cualquier par clave-valor sensible recibido
   accidentalmente y lo sustituye por `[REDACTADO]` antes de guardar el evento
   en el archivo y en SQLite.

Las contraseñas de los usuarios se almacenan como hashes y no pueden recuperarse
desde la tabla `usuarios`.

## Prueba realizada

Se envió un evento controlado con valores ficticios para `password`, `token`,
`cookie` y `authorization`. El resultado persistido fue:

```text
password=[REDACTADO]; token=[REDACTADO]; cookie=[REDACTADO]; authorization=[REDACTADO]
```

Se verificó que los cuatro valores originales no aparecieran en
`logs/seguridad.log` ni en la tabla `eventos_seguridad`.

## Conclusión

Un log debe registrar el evento, el usuario, la fecha, el nivel y un detalle
operativo, pero nunca el secreto utilizado. Omitir el dato sensible es la opción
preferida; la redacción automática funciona como defensa adicional ante errores
de programación.
