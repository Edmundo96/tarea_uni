# Práctica 2 - Intentos fallidos

Aquí seguimos con el login, pero ahora guardando más información cuando falla.
Por cada intento anotamos la fecha, el usuario escrito, el motivo interno, la
IP y el número de intento consecutivo.

El mensaje de la pantalla siempre dice "Usuario o contraseña incorrectos". Lo
dejamos así para que una persona no pueda averiguar cuáles usuarios existen.
El motivo real sí se conserva en la base para que el administrador lo revise.

Cuando el usuario logra iniciar sesión, su contador vuelve a cero, aunque el
historial anterior no se borra.

## Lo que se puede revisar

El reporte está en `http://127.0.0.1:5000/reporte-intentos` y solo abre con una
cuenta administradora. Para las pruebas usamos `admin` / `Admin123!`.

La consulta principal fue esta:

```sql
SELECT fecha_hora, usuario, motivo, numero_intento, direccion_ip
FROM intentos_fallidos
ORDER BY id DESC;
```

## Evidencias

- `01_reporte_protegido.png`: el reporte no abre sin sesión.
- `02_mensaje_generico.png`: mensaje mostrado después de fallar el login.
- `03_reporte_intentos.png`: historial visto desde la cuenta admin.
- `04_log_intentos.png`: intentos escritos en el log.

Revisamos además que ninguna contraseña apareciera en esas evidencias.
