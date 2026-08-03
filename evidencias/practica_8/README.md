# Práctica 8 - Proyecto integrador

Esta última práctica no fue otra aplicación aparte. Lo que hicimos fue juntar
y revisar todo lo de las prácticas anteriores para comprobar que funciona como
un solo proyecto.

El flujo comienza en el login. Dependiendo de la cuenta se aplican los roles de
administrador, usuario o invitado. Los inicios de sesión, los rechazos y los
accesos a zonas protegidas quedan registrados. Desde el perfil también se
pueden cambiar datos y esos cambios aparecen en la bitácora de auditoría.

El administrador tiene acceso a los reportes de intentos fallidos, accesos por
rol, cambios de perfil y logs de la base de datos. Estos últimos se pueden
filtrar y muestran los niveles `DEBUG`, `INFO`, `WARNING` y `ERROR`.

También quedó conectado el manejo de errores 500. Al usuario se le muestra un
mensaje sencillo y el detalle técnico necesario se guarda en el log sin poner
contraseñas, tokens o cookies.

## Cuentas usadas para revisar el proyecto

- `admin` / `Admin123!`
- `usuario_demo` / `Usuario123!`
- `invitado_demo` / `Invitado123!`

Son cuentas de demostración. Las contraseñas están almacenadas como hashes y se
pueden cambiar usando variables de entorno.

## Capturas finales

- `01_login.png`: entrada de la aplicación.
- `02_inicio_admin.png`: menú completo de la cuenta administradora.
- `03_panel_restringido.png`: sección que requiere sesión.
- `04_zona_administrador.png`: ejemplo del control por rol.
- `05_perfil.png`: consulta y edición de datos personales.
- `06_auditoria.png`: cambios guardados en la bitácora.
- `07_logs_integrados.png`: eventos de todas las prácticas en un solo reporte.
- `08_error_500.png`: mensaje seguro ante un error interno.

Para la última imagen levantamos una ruta de error solamente en el proceso de
captura. Esa ruta no quedó agregada al código normal de la aplicación.

Con estas capturas se ve el recorrido completo: autenticación, permisos,
registro de accesos, cambios de datos, consulta de logs y manejo de errores.
Ese es el producto final que pide la práctica 8.
