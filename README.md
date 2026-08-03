# Prácticas de logs y seguridad web

Este repositorio contiene las ocho prácticas del trabajo de logs. La aplicación
está hecha con Flask y SQLite, y reúne login, intentos fallidos, roles,
auditoría de cambios, logs en base de datos y niveles de severidad.

## Cómo ejecutarla

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app app run
```

Después se abre `http://127.0.0.1:5000/login`.

Las cuentas de demostración son:

- `admin` / `Admin123!`
- `usuario_demo` / `Usuario123!`
- `invitado_demo` / `Invitado123!`

Las contraseñas se guardan como hashes en SQLite. La base se crea
automáticamente la primera vez que se inicia el proyecto.

## Evidencias

Cada práctica tiene su explicación y sus capturas dentro de `evidencias/`.
La carpeta `evidencias/practica_8` muestra el recorrido final de toda la
aplicación funcionando como un solo proyecto.
