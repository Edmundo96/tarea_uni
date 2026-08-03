ACCESS_EVENT_LABELS = {
    "ACCESO_AUTORIZADO_ROL": ("Autorizado", "allowed"),
    "ACCESO_DENEGADO_ROL": ("Denegado", "denied"),
    "ACCESO_NO_AUTORIZADO": ("Anónimo", "anonymous"),
}


def _parse_detail_fields(detail):
    fields = {}
    for segment in (detail or "").split(";"):
        segment = segment.strip()
        if "=" not in segment:
            continue
        key, value = segment.split("=", 1)
        fields[key.strip()] = value.strip()
    return fields


def _legacy_route(detail):
    prefixes = ("Acceso denegado a ", "Intento de acceso a ")
    for prefix in prefixes:
        if (detail or "").startswith(prefix):
            return detail[len(prefix) :].split(";", 1)[0].strip()
    return "-"


def format_access_event(row):
    """Convierte el detalle del log en columnas aptas para el reporte."""
    fields = _parse_detail_fields(row["detalle"])
    label, css_class = ACCESS_EVENT_LABELS.get(
        row["evento"],
        (row["evento"], "unknown"),
    )

    return {
        "id": row["id"],
        "fecha_hora": row["fecha_hora"],
        "usuario": row["usuario"] or "desconocido",
        "evento": row["evento"],
        "resultado": label,
        "resultado_clase": css_class,
        "nivel": row["nivel"],
        "ruta": fields.get("ruta", _legacy_route(row["detalle"])),
        "rol_actual": fields.get("rol_actual", fields.get("rol", "-")),
        "roles_requeridos": fields.get("roles_requeridos", "-"),
        "direccion_ip": fields.get("ip", "-"),
    }
