-- Práctica 6. Consultas de logs almacenados en SQLite.

-- 1. Mostrar los 200 eventos más recientes con todos los campos requeridos.
SELECT id, fecha_hora, usuario, evento, nivel, detalle
FROM eventos_seguridad
ORDER BY id DESC
LIMIT 200;

-- 2. Consultar los eventos que requieren atención.
SELECT id, fecha_hora, usuario, evento, nivel, detalle
FROM eventos_seguridad
WHERE nivel IN ('WARNING', 'ERROR')
ORDER BY id DESC;

-- 3. Contar los registros por nivel de severidad.
SELECT nivel, COUNT(*) AS total
FROM eventos_seguridad
GROUP BY nivel
ORDER BY total DESC, nivel;

-- 4. Contar cada tipo de evento.
SELECT evento, COUNT(*) AS total
FROM eventos_seguridad
GROUP BY evento
ORDER BY total DESC, evento;

-- 5. Resumir los eventos registrados por usuario.
SELECT
    COALESCE(usuario, 'sin_usuario') AS usuario,
    COUNT(*) AS total,
    MIN(fecha_hora) AS primer_evento,
    MAX(fecha_hora) AS ultimo_evento
FROM eventos_seguridad
GROUP BY COALESCE(usuario, 'sin_usuario')
ORDER BY total DESC, usuario;

-- 6. Ejemplo de consulta para una cuenta concreta.
SELECT id, fecha_hora, usuario, evento, nivel, detalle
FROM eventos_seguridad
WHERE usuario = 'admin'
ORDER BY id DESC;

-- 7. Consultar los eventos del día actual según la hora de SQLite.
SELECT id, fecha_hora, usuario, evento, nivel, detalle
FROM eventos_seguridad
WHERE date(fecha_hora) = date('now', 'localtime')
ORDER BY id DESC;

-- 8. Resumen general utilizado por el reporte web.
SELECT
    COUNT(*) AS total,
    SUM(CASE WHEN nivel = 'DEBUG' THEN 1 ELSE 0 END) AS debug,
    SUM(CASE WHEN nivel = 'INFO' THEN 1 ELSE 0 END) AS info,
    SUM(CASE WHEN nivel = 'WARNING' THEN 1 ELSE 0 END) AS warning,
    SUM(CASE WHEN nivel = 'ERROR' THEN 1 ELSE 0 END) AS error
FROM eventos_seguridad;
