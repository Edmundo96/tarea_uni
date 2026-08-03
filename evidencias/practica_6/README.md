# Práctica 6 - Logs guardados en la base de datos

Aunque desde las primeras prácticas ya estábamos usando SQLite, aquí ordenamos
esa parte para que cumpliera directamente con lo que pide el documento. La
tabla se llama `eventos_seguridad` y tiene estos campos:

```text
id, fecha_hora, usuario, evento, nivel, detalle
```

La función de registro primero limpia los valores y después hace una inserción
con parámetros. Los niveles permitidos son `DEBUG`, `INFO`, `WARNING` y
`ERROR`. También agregamos índices porque la tabla ya empezó a tener bastantes
registros y se consulta seguido por fecha, usuario, evento y nivel.

## Consultas y reporte

En `consultas_practica_6.sql` dejamos ocho consultas. Hay ejemplos para ver los
últimos eventos, agrupar por nivel o tipo, buscar por usuario y revisar un
periodo.

Para no depender únicamente de la consola hicimos el reporte
`http://127.0.0.1:5000/reporte-logs`. Solo lo puede abrir el administrador y
permite filtrar por:

- nivel;
- usuario;
- evento;
- fecha inicial y final.

Los filtros usan parámetros y los valores que no existen se rechazan. También
probamos una cadena parecida a una inyección SQL y no se tomó como consulta.

## Lo que quedó en la carpeta

- `consultas_practica_6.sql`: las consultas para entregar.
- `01_reporte_general.png`: reporte sin filtros.
- `02_filtro_warning.png`: ejemplo filtrado por `WARNING`.
- `03_acceso_denegado.png`: un usuario normal intentando entrar.
- `04_resultados_sql.png`: resultados obtenidos desde SQLite.
- `resultados_consultas.html`: archivo usado para esa última captura.

Al final los eventos se pueden revisar tanto en SQL como desde la aplicación,
que era lo que buscábamos en esta práctica.
