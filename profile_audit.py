from database import get_db


AUDITABLE_PROFILE_FIELDS = ("nombre", "correo", "telefono")


class ProfileAuditError(Exception):
    """Error base de las operaciones auditadas sobre perfiles."""


class ProfileNotFoundError(ProfileAuditError):
    """El actor o el perfil afectado no existe o no está activo."""


class InvalidProfileFieldsError(ProfileAuditError):
    """La operación contiene campos que no se pueden auditar."""


def _clean_metadata(value, fallback):
    cleaned = str(value or fallback)
    return cleaned.replace("\r", " ").replace("\n", " ").replace("\t", " ")[:255]


def _validate_new_values(new_values):
    if not isinstance(new_values, dict):
        raise InvalidProfileFieldsError("Los valores del perfil deben ser un diccionario.")

    unknown_fields = set(new_values) - set(AUDITABLE_PROFILE_FIELDS)
    if unknown_fields:
        raise InvalidProfileFieldsError("La operación contiene campos no permitidos.")

    for field, value in new_values.items():
        if not isinstance(value, str):
            raise InvalidProfileFieldsError(
                f"El campo permitido '{field}' debe contener texto."
            )


def update_profile_with_audit(
    actor_user_id,
    affected_user_id,
    new_values,
    ip_address,
):
    """Actualiza un perfil y registra cada cambio en una sola transacción."""
    _validate_new_values(new_values)
    db = get_db()

    try:
        db.execute("BEGIN IMMEDIATE")

        actor = db.execute(
            """
            SELECT usuario
            FROM usuarios
            WHERE id = ? AND activo = 1
            """,
            (actor_user_id,),
        ).fetchone()
        affected_profile = db.execute(
            """
            SELECT
                u.usuario,
                p.nombre,
                p.correo,
                p.telefono
            FROM usuarios AS u
            JOIN perfiles_usuario AS p ON p.usuario_id = u.id
            WHERE u.id = ? AND u.activo = 1
            """,
            (affected_user_id,),
        ).fetchone()

        if actor is None or affected_profile is None:
            raise ProfileNotFoundError(
                "El usuario actor o el perfil afectado no está disponible."
            )

        changes = []
        for field in AUDITABLE_PROFILE_FIELDS:
            if field not in new_values:
                continue

            old_value = affected_profile[field]
            new_value = new_values[field]
            if old_value != new_value:
                changes.append(
                    {
                        "campo": field,
                        "valor_anterior": old_value,
                        "valor_nuevo": new_value,
                    }
                )

        if not changes:
            db.commit()
            return []

        assignments = ", ".join(f"{change['campo']} = ?" for change in changes)
        update_values = [change["valor_nuevo"] for change in changes]
        db.execute(
            f"""
            UPDATE perfiles_usuario
            SET {assignments}, fecha_actualizacion = CURRENT_TIMESTAMP
            WHERE usuario_id = ?
            """,
            (*update_values, affected_user_id),
        )

        safe_ip = _clean_metadata(ip_address, "desconocida")
        for change in changes:
            db.execute(
                """
                INSERT INTO auditoria_cambios (
                    usuario_actor,
                    usuario_afectado,
                    campo_modificado,
                    valor_anterior,
                    valor_nuevo,
                    direccion_ip
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    actor["usuario"],
                    affected_profile["usuario"],
                    change["campo"],
                    change["valor_anterior"],
                    change["valor_nuevo"],
                    safe_ip,
                ),
            )

        db.commit()
        return changes
    except Exception:
        db.rollback()
        raise
