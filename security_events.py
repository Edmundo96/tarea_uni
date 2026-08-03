import logging
import re
from logging.handlers import RotatingFileHandler
from pathlib import Path

import click
from flask import current_app

from database import get_db


LOG_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
}

LEVEL_CRITERIA = {
    "DEBUG": "Información técnica útil para diagnóstico.",
    "INFO": "Operación normal completada correctamente.",
    "WARNING": "Situación anómala o intento de acceso que requiere atención.",
    "ERROR": "Fallo interno que impidió completar una operación.",
}

SENSITIVE_DATA_PATTERN = re.compile(
    r"\b(password|contraseña|contrasena|token|cookie|authorization|secret|api[_-]?key)"
    r"\s*([=:])\s*([^;|,\r\n]+)",
    re.IGNORECASE,
)


def _sanitize_log_value(value):
    """Evita saltos de línea y caracteres que puedan falsificar entradas."""
    if value is None:
        return "-"

    return str(value).replace("\r", " ").replace("\n", " ").replace("\t", " ")[:500]


def redact_sensitive_data(value):
    """Oculta secretos expresados como pares clave-valor."""
    sanitized_value = _sanitize_log_value(value)
    return SENSITIVE_DATA_PATTERN.sub(
        lambda match: f"{match.group(1)}{match.group(2)}[REDACTADO]",
        sanitized_value,
    )


def init_security_events(app):
    """Configura el archivo rotativo dedicado a eventos de seguridad."""
    log_path = Path(app.config["SECURITY_LOG_FILE"])
    log_path.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(f"security_events.{app.import_name}")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    for existing_handler in logger.handlers[:]:
        existing_handler.close()
        logger.removeHandler(existing_handler)

    handler = RotatingFileHandler(
        log_path,
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8",
    )
    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    logger.addHandler(handler)
    app.extensions["security_events_logger"] = logger
    app.cli.add_command(demo_log_levels_command)


def register_security_event(user, event, level, detail):
    """Guarda un evento en el archivo de log y en SQLite."""
    normalized_level = level.upper()
    if normalized_level not in LOG_LEVELS:
        raise ValueError(f"Nivel de log no válido: {level}")

    safe_user = _sanitize_log_value(user)
    safe_event = _sanitize_log_value(event)
    safe_detail = redact_sensitive_data(detail)

    logger = current_app.extensions["security_events_logger"]
    logger.log(
        LOG_LEVELS[normalized_level],
        "usuario=%s | evento=%s | detalle=%s",
        safe_user,
        safe_event,
        safe_detail,
    )

    db = get_db()
    db.execute(
        """
        INSERT INTO eventos_seguridad (usuario, evento, nivel, detalle)
        VALUES (?, ?, ?, ?)
        """,
        (safe_user, safe_event, normalized_level, safe_detail),
    )
    db.commit()


@click.command("demo-log-levels")
def demo_log_levels_command():
    """Registra una muestra controlada de cada nivel para fines académicos."""
    for level, criterion in LEVEL_CRITERIA.items():
        register_security_event(
            "sistema",
            f"DEMOSTRACION_NIVEL_{level}",
            level,
            f"Evento académico controlado; criterio={criterion}",
        )

    click.echo("Se registró un evento de demostración para cada nivel.")
