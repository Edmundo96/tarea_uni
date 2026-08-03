from database import get_db


FAILURE_USER_NOT_FOUND = "Usuario inexistente"
FAILURE_USER_DISABLED = "Usuario desactivado"
FAILURE_WRONG_PASSWORD = "Contraseña incorrecta"


def determine_failure_reason(user):
    """Determina el motivo interno sin cambiar el mensaje mostrado al visitante."""
    if user is None:
        return FAILURE_USER_NOT_FOUND

    if not user["activo"]:
        return FAILURE_USER_DISABLED

    return FAILURE_WRONG_PASSWORD


def _normalize_value(value, fallback):
    normalized = str(value or fallback)
    return normalized.replace("\r", " ").replace("\n", " ").replace("\t", " ")[:255]


def record_failed_attempt(user, reason, ip_address):
    """Incrementa el contador y conserva el intento en el historial."""
    db = get_db()
    safe_user = _normalize_value(user, "desconocido")
    safe_reason = _normalize_value(reason, "Motivo desconocido")
    safe_ip = _normalize_value(ip_address, "desconocida")

    current_state = db.execute(
        """
        SELECT intentos_consecutivos
        FROM estado_intentos_login
        WHERE usuario = ?
        """,
        (safe_user,),
    ).fetchone()

    attempt_number = (
        current_state["intentos_consecutivos"] + 1
        if current_state is not None
        else 1
    )

    db.execute(
        """
        INSERT INTO estado_intentos_login (
            usuario,
            intentos_consecutivos,
            fecha_actualizacion
        )
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(usuario) DO UPDATE SET
            intentos_consecutivos = excluded.intentos_consecutivos,
            fecha_actualizacion = CURRENT_TIMESTAMP
        """,
        (safe_user, attempt_number),
    )
    db.execute(
        """
        INSERT INTO intentos_fallidos (
            usuario,
            motivo,
            numero_intento,
            direccion_ip
        )
        VALUES (?, ?, ?, ?)
        """,
        (safe_user, safe_reason, attempt_number, safe_ip),
    )
    db.commit()

    return attempt_number


def reset_failed_attempt_counter(user):
    """Reinicia la racha actual sin eliminar el historial de intentos."""
    db = get_db()
    safe_user = _normalize_value(user, "desconocido")
    current_state = db.execute(
        """
        SELECT intentos_consecutivos
        FROM estado_intentos_login
        WHERE usuario = ?
        """,
        (safe_user,),
    ).fetchone()
    previous_attempts = (
        current_state["intentos_consecutivos"]
        if current_state is not None
        else 0
    )

    db.execute(
        "DELETE FROM estado_intentos_login WHERE usuario = ?",
        (safe_user,),
    )
    db.commit()

    return previous_attempts
