CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    rol TEXT NOT NULL DEFAULT 'invitado'
        CHECK (rol IN ('administrador', 'usuario', 'invitado')),
    activo INTEGER NOT NULL DEFAULT 1
        CHECK (activo IN (0, 1)),
    fecha_creacion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS perfiles_usuario (
    usuario_id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL DEFAULT ''
        CHECK (length(nombre) <= 100),
    correo TEXT NOT NULL DEFAULT ''
        CHECK (length(correo) <= 254),
    telefono TEXT NOT NULL DEFAULT ''
        CHECK (length(telefono) <= 30),
    fecha_actualizacion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS auditoria_cambios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_hora TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    usuario_actor TEXT NOT NULL,
    usuario_afectado TEXT NOT NULL,
    campo_modificado TEXT NOT NULL
        CHECK (campo_modificado IN ('nombre', 'correo', 'telefono')),
    valor_anterior TEXT NOT NULL,
    valor_nuevo TEXT NOT NULL,
    direccion_ip TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS eventos_seguridad (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_hora TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    usuario TEXT,
    evento TEXT NOT NULL,
    nivel TEXT NOT NULL
        CHECK (nivel IN ('DEBUG', 'INFO', 'WARNING', 'ERROR')),
    detalle TEXT
);

CREATE TABLE IF NOT EXISTS intentos_fallidos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_hora TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    usuario TEXT NOT NULL,
    motivo TEXT NOT NULL,
    numero_intento INTEGER NOT NULL
        CHECK (numero_intento >= 1),
    direccion_ip TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS estado_intentos_login (
    usuario TEXT PRIMARY KEY,
    intentos_consecutivos INTEGER NOT NULL DEFAULT 0
        CHECK (intentos_consecutivos >= 0),
    fecha_actualizacion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_eventos_fecha
ON eventos_seguridad (fecha_hora);

CREATE INDEX IF NOT EXISTS idx_eventos_usuario
ON eventos_seguridad (usuario);

CREATE INDEX IF NOT EXISTS idx_eventos_nivel
ON eventos_seguridad (nivel);

CREATE INDEX IF NOT EXISTS idx_eventos_evento_fecha
ON eventos_seguridad (evento, fecha_hora DESC);

CREATE INDEX IF NOT EXISTS idx_eventos_nivel_fecha
ON eventos_seguridad (nivel, fecha_hora DESC);

CREATE INDEX IF NOT EXISTS idx_intentos_usuario_fecha
ON intentos_fallidos (usuario, fecha_hora);

CREATE INDEX IF NOT EXISTS idx_intentos_ip_fecha
ON intentos_fallidos (direccion_ip, fecha_hora);

CREATE INDEX IF NOT EXISTS idx_auditoria_fecha
ON auditoria_cambios (fecha_hora);

CREATE INDEX IF NOT EXISTS idx_auditoria_actor_fecha
ON auditoria_cambios (usuario_actor, fecha_hora);

CREATE INDEX IF NOT EXISTS idx_auditoria_afectado_fecha
ON auditoria_cambios (usuario_afectado, fecha_hora);
