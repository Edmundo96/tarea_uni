import os
import secrets
from datetime import date, timedelta
from functools import wraps

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from access_report import format_access_event
from database import get_db, init_app, init_db
from failed_attempts import (
    determine_failure_reason,
    record_failed_attempt,
    reset_failed_attempt_counter,
)
from profile_audit import ProfileNotFoundError, update_profile_with_audit
from profile_validation import validate_profile_values
from security_events import init_security_events, register_security_event

app = Flask(__name__)
app.config.from_mapping(
    DATABASE=os.path.join(app.instance_path, "practicas.db"),
    SECURITY_LOG_FILE=os.path.join(app.root_path, "logs", "seguridad.log"),
    SECRET_KEY=os.environ.get("SECRET_KEY", secrets.token_hex(32)),
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get(
        "SESSION_COOKIE_SECURE",
        "",
    ).lower()
    in {"1", "true", "yes"},
    INITIAL_ADMIN_USER=os.environ.get("INITIAL_ADMIN_USER", "admin"),
    INITIAL_ADMIN_PASSWORD=os.environ.get(
        "INITIAL_ADMIN_PASSWORD",
        "Admin123!",
    ),
    INITIAL_REGULAR_USER=os.environ.get(
        "INITIAL_REGULAR_USER",
        "usuario_demo",
    ),
    INITIAL_REGULAR_PASSWORD=os.environ.get(
        "INITIAL_REGULAR_PASSWORD",
        "Usuario123!",
    ),
    INITIAL_GUEST_USER=os.environ.get(
        "INITIAL_GUEST_USER",
        "invitado_demo",
    ),
    INITIAL_GUEST_PASSWORD=os.environ.get(
        "INITIAL_GUEST_PASSWORD",
        "Invitado123!",
    ),
)

init_app(app)
init_security_events(app)

with app.app_context():
    init_db()


def client_ip():
    return request.remote_addr or "desconocida"


def get_csrf_token():
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_urlsafe(32)
    return session["_csrf_token"]


def valid_csrf_token(submitted_token):
    stored_token = session.get("_csrf_token", "")
    return bool(
        submitted_token
        and stored_token
        and secrets.compare_digest(submitted_token, stored_token)
    )


def register_role_access_event(user, event, level, current_role, required_roles):
    register_security_event(
        user,
        event,
        level,
        (
            f"ruta={request.path}; rol_actual={current_role}; "
            f"roles_requeridos={','.join(sorted(required_roles))}; "
            f"ip={client_ip()}"
        ),
    )


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "usuario_id" not in session:
            register_security_event(
                "anonimo",
                "ACCESO_NO_AUTORIZADO",
                "WARNING",
                f"Intento de acceso a {request.path}; ip={client_ip()}",
            )
            flash("Debes iniciar sesión para acceder a esa página.", "warning")
            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped_view


def roles_required(*allowed_roles):
    valid_roles = {"administrador", "usuario", "invitado"}
    requested_roles = set(allowed_roles)

    if not requested_roles or not requested_roles.issubset(valid_roles):
        raise ValueError("Debes indicar uno o más roles válidos.")

    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if "usuario_id" not in session:
                register_role_access_event(
                    "anonimo",
                    "ACCESO_NO_AUTORIZADO",
                    "WARNING",
                    "anonimo",
                    requested_roles,
                )
                flash("Debes iniciar sesión para acceder a esa página.", "warning")
                return redirect(url_for("login"))

            current_user = get_db().execute(
                """
                SELECT id, usuario, rol, activo
                FROM usuarios
                WHERE id = ?
                """,
                (session["usuario_id"],),
            ).fetchone()

            if current_user is None or not current_user["activo"]:
                register_security_event(
                    session.get("usuario", "desconocido"),
                    "SESION_INVALIDA",
                    "WARNING",
                    f"Sesión sin usuario activo; ruta={request.path}; ip={client_ip()}",
                )
                session.clear()
                flash(
                    "Tu sesión ya no es válida. Inicia sesión nuevamente.",
                    "warning",
                )
                return redirect(url_for("login"))

            session["usuario"] = current_user["usuario"]
            session["rol"] = current_user["rol"]

            if current_user["rol"] not in requested_roles:
                register_role_access_event(
                    current_user["usuario"],
                    "ACCESO_DENEGADO_ROL",
                    "WARNING",
                    current_user["rol"],
                    requested_roles,
                )
                return render_template("403.html"), 403

            register_role_access_event(
                current_user["usuario"],
                "ACCESO_AUTORIZADO_ROL",
                "INFO",
                current_user["rol"],
                requested_roles,
            )
            return view(*args, **kwargs)

        return wrapped_view

    return decorator

@app.route("/")
def inicio():
    return render_template(
        "inicio.html",
        usuario=session.get("usuario"),
        rol=session.get("rol"),
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    mensaje = None

    if request.method == "GET" and "usuario_id" in session:
        return redirect(url_for("inicio"))

    if request.method == "GET":
        register_security_event(
            "anonimo",
            "FORMULARIO_LOGIN_MOSTRADO",
            "DEBUG",
            f"Formulario de autenticación solicitado; ip={client_ip()}",
        )

    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        password = request.form.get("password", "")
        usuario_db = get_db().execute(
            """
            SELECT id, usuario, password_hash, rol, activo
            FROM usuarios
            WHERE usuario = ?
            """,
            (usuario,),
        ).fetchone()

        if (
            usuario_db is not None
            and usuario_db["activo"]
            and check_password_hash(usuario_db["password_hash"], password)
        ):
            previous_failed_attempts = reset_failed_attempt_counter(
                usuario_db["usuario"]
            )
            session.clear()
            session.permanent = True
            session["usuario_id"] = usuario_db["id"]
            session["usuario"] = usuario_db["usuario"]
            session["rol"] = usuario_db["rol"]

            register_security_event(
                usuario_db["usuario"],
                "LOGIN_EXITOSO",
                "INFO",
                (
                    f"Inicio de sesión válido; "
                    f"intentos_reiniciados={previous_failed_attempts}; "
                    f"ip={client_ip()}"
                ),
            )
            return redirect(url_for("inicio"))
        else:
            failure_reason = determine_failure_reason(usuario_db)
            attempt_number = record_failed_attempt(
                usuario or "desconocido",
                failure_reason,
                client_ip(),
            )
            register_security_event(
                usuario or "desconocido",
                "LOGIN_FALLIDO",
                "WARNING",
                (
                    f"motivo={failure_reason}; "
                    f"numero_intento={attempt_number}; "
                    f"ip={client_ip()}"
                ),
            )
            mensaje = "Usuario o contraseña incorrectos"

    return render_template("login.html", mensaje=mensaje)


@app.route("/panel")
@login_required
def panel():
    register_security_event(
        session["usuario"],
        "ACCESO_RUTA_RESTRINGIDA",
        "INFO",
        f"Acceso autorizado a /panel; rol={session['rol']}; ip={client_ip()}",
    )
    return render_template(
        "panel.html",
        usuario=session["usuario"],
        rol=session["rol"],
    )


@app.route("/zona-administrador")
@roles_required("administrador")
def administrator_area():
    return render_template(
        "zona_roles.html",
        titulo="Zona de administración",
        descripcion="Contenido exclusivo para cuentas administradoras.",
        roles_permitidos=("administrador",),
        usuario=session["usuario"],
        rol=session["rol"],
    )


@app.route("/zona-usuario")
@roles_required("administrador", "usuario")
def user_area():
    return render_template(
        "zona_roles.html",
        titulo="Zona de usuario",
        descripcion="Contenido para administradores y usuarios normales.",
        roles_permitidos=("administrador", "usuario"),
        usuario=session["usuario"],
        rol=session["rol"],
    )


@app.route("/zona-invitado")
@roles_required("administrador", "usuario", "invitado")
def guest_area():
    return render_template(
        "zona_roles.html",
        titulo="Zona de invitado",
        descripcion="Contenido disponible para cualquier cuenta autenticada.",
        roles_permitidos=("administrador", "usuario", "invitado"),
        usuario=session["usuario"],
        rol=session["rol"],
    )


@app.route("/perfil", methods=["GET", "POST"])
@login_required
def profile():
    user_profile = get_db().execute(
        """
        SELECT
            u.usuario,
            u.rol,
            u.activo,
            p.nombre,
            p.correo,
            p.telefono,
            p.fecha_actualizacion
        FROM usuarios AS u
        JOIN perfiles_usuario AS p ON p.usuario_id = u.id
        WHERE u.id = ?
        """,
        (session["usuario_id"],),
    ).fetchone()

    if user_profile is None or not user_profile["activo"]:
        register_security_event(
            session.get("usuario", "desconocido"),
            "PERFIL_NO_DISPONIBLE",
            "WARNING",
            f"Perfil inexistente o usuario inactivo; ip={client_ip()}",
        )
        session.clear()
        flash("Tu perfil no está disponible. Inicia sesión nuevamente.", "warning")
        return redirect(url_for("login"))

    values = {
        "nombre": user_profile["nombre"],
        "correo": user_profile["correo"],
        "telefono": user_profile["telefono"],
    }
    errors = {}

    if request.method == "POST":
        if not valid_csrf_token(request.form.get("csrf_token")):
            register_security_event(
                user_profile["usuario"],
                "CSRF_INVALIDO",
                "WARNING",
                f"Token CSRF inválido al editar el perfil; ip={client_ip()}",
            )
            session.pop("_csrf_token", None)
            errors["formulario"] = (
                "La solicitud no es válida. Actualiza la página e inténtalo de nuevo."
            )
            return (
                render_template(
                    "perfil.html",
                    perfil=user_profile,
                    valores=values,
                    errores=errors,
                    csrf_token=get_csrf_token(),
                ),
                400,
            )

        values, errors = validate_profile_values(request.form)
        if errors:
            register_security_event(
                user_profile["usuario"],
                "ACTUALIZACION_PERFIL_RECHAZADA",
                "WARNING",
                (
                    "Validación incorrecta en campos="
                    f"{','.join(sorted(errors))}; ip={client_ip()}"
                ),
            )
            return (
                render_template(
                    "perfil.html",
                    perfil=user_profile,
                    valores=values,
                    errores=errors,
                    csrf_token=get_csrf_token(),
                ),
                422,
            )

        try:
            changes = update_profile_with_audit(
                session["usuario_id"],
                session["usuario_id"],
                values,
                client_ip(),
            )
        except ProfileNotFoundError:
            register_security_event(
                user_profile["usuario"],
                "ACTUALIZACION_PERFIL_FALLIDA",
                "ERROR",
                f"Actor o perfil no disponible; ip={client_ip()}",
            )
            session.clear()
            flash("No fue posible actualizar el perfil.", "warning")
            return redirect(url_for("login"))

        session.pop("_csrf_token", None)
        if changes:
            changed_fields = ",".join(change["campo"] for change in changes)
            register_security_event(
                user_profile["usuario"],
                "ACTUALIZACION_PERFIL",
                "INFO",
                (
                    f"Campos modificados={changed_fields}; "
                    f"total={len(changes)}; ip={client_ip()}"
                ),
            )
            flash(
                f"Perfil actualizado. Se auditaron {len(changes)} cambio(s).",
                "info",
            )
        else:
            register_security_event(
                user_profile["usuario"],
                "ACTUALIZACION_PERFIL_SIN_CAMBIOS",
                "INFO",
                f"Envío sin modificaciones; ip={client_ip()}",
            )
            flash("No se detectaron cambios en el perfil.", "info")

        return redirect(url_for("profile"))

    register_security_event(
        user_profile["usuario"],
        "CONSULTA_PERFIL",
        "INFO",
        f"Consulta del perfil propio; ip={client_ip()}",
    )

    return render_template(
        "perfil.html",
        perfil=user_profile,
        valores=values,
        errores=errors,
        csrf_token=get_csrf_token(),
    )


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    register_security_event(
        session["usuario"],
        "CIERRE_SESION",
        "INFO",
        f"Cierre de sesión; ip={client_ip()}",
    )
    session.clear()
    flash("La sesión se cerró correctamente.", "info")
    return redirect(url_for("login"))


@app.route("/reporte-intentos")
@roles_required("administrador")
def failed_attempts_report():
    db = get_db()
    attempts = db.execute(
        """
        SELECT
            id,
            fecha_hora,
            usuario,
            motivo,
            numero_intento,
            direccion_ip
        FROM intentos_fallidos
        ORDER BY id DESC
        """
    ).fetchall()
    summary = db.execute(
        """
        SELECT
            COUNT(*) AS total,
            COUNT(DISTINCT usuario) AS usuarios,
            COALESCE(MAX(numero_intento), 0) AS maximo_intentos
        FROM intentos_fallidos
        """
    ).fetchone()

    register_security_event(
        session["usuario"],
        "ACCESO_REPORTE_INTENTOS",
        "INFO",
        f"Consulta del reporte de intentos fallidos; ip={client_ip()}",
    )

    return render_template(
        "reporte_intentos.html",
        intentos=attempts,
        resumen=summary,
    )


@app.route("/reporte-accesos")
@roles_required("administrador")
def access_events_report():
    db = get_db()
    event_names = (
        "ACCESO_AUTORIZADO_ROL",
        "ACCESO_DENEGADO_ROL",
        "ACCESO_NO_AUTORIZADO",
    )
    rows = db.execute(
        """
        SELECT id, fecha_hora, usuario, evento, nivel, detalle
        FROM eventos_seguridad
        WHERE evento IN (?, ?, ?)
        ORDER BY id DESC
        LIMIT 200
        """,
        event_names,
    ).fetchall()
    summary = db.execute(
        """
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN evento = 'ACCESO_AUTORIZADO_ROL' THEN 1 ELSE 0 END)
                AS autorizados,
            SUM(CASE WHEN evento = 'ACCESO_DENEGADO_ROL' THEN 1 ELSE 0 END)
                AS denegados,
            SUM(CASE WHEN evento = 'ACCESO_NO_AUTORIZADO' THEN 1 ELSE 0 END)
                AS anonimos
        FROM eventos_seguridad
        WHERE evento IN (?, ?, ?)
        """,
        event_names,
    ).fetchone()

    return render_template(
        "reporte_accesos.html",
        eventos=[format_access_event(row) for row in rows],
        resumen=summary,
    )


@app.route("/reporte-logs")
@roles_required("administrador")
def database_logs_report():
    db = get_db()
    allowed_levels = ("DEBUG", "INFO", "WARNING", "ERROR")
    users = [
        row["usuario"]
        for row in db.execute(
            """
            SELECT DISTINCT usuario
            FROM eventos_seguridad
            WHERE usuario IS NOT NULL AND usuario != ''
            ORDER BY usuario
            """
        ).fetchall()
    ]
    event_names = [
        row["evento"]
        for row in db.execute(
            """
            SELECT DISTINCT evento
            FROM eventos_seguridad
            ORDER BY evento
            """
        ).fetchall()
    ]

    filters = {
        "nivel": request.args.get("nivel", "").strip().upper(),
        "usuario": request.args.get("usuario", "").strip(),
        "evento": request.args.get("evento", "").strip(),
        "fecha_desde": request.args.get("fecha_desde", "").strip(),
        "fecha_hasta": request.args.get("fecha_hasta", "").strip(),
    }
    conditions = []
    parameters = []

    if filters["nivel"]:
        if filters["nivel"] in allowed_levels:
            conditions.append("nivel = ?")
            parameters.append(filters["nivel"])
        else:
            filters["nivel"] = ""
            flash("El nivel seleccionado no es válido.", "warning")

    for field, available_values in (
        ("usuario", users),
        ("evento", event_names),
    ):
        if filters[field]:
            if filters[field] in available_values:
                conditions.append(f"{field} = ?")
                parameters.append(filters[field])
            else:
                filters[field] = ""
                flash(f"El filtro de {field} no es válido.", "warning")

    parsed_dates = {}
    for field in ("fecha_desde", "fecha_hasta"):
        if not filters[field]:
            continue
        try:
            parsed_dates[field] = date.fromisoformat(filters[field])
        except ValueError:
            filters[field] = ""
            flash("Una de las fechas proporcionadas no es válida.", "warning")

    if (
        "fecha_desde" in parsed_dates
        and "fecha_hasta" in parsed_dates
        and parsed_dates["fecha_desde"] > parsed_dates["fecha_hasta"]
    ):
        filters["fecha_desde"] = ""
        filters["fecha_hasta"] = ""
        parsed_dates.clear()
        flash("La fecha inicial no puede ser posterior a la final.", "warning")

    if "fecha_desde" in parsed_dates:
        conditions.append("date(fecha_hora) >= date(?)")
        parameters.append(filters["fecha_desde"])
    if "fecha_hasta" in parsed_dates:
        conditions.append("date(fecha_hora) <= date(?)")
        parameters.append(filters["fecha_hasta"])

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    events = db.execute(
        f"""
        SELECT id, fecha_hora, usuario, evento, nivel, detalle
        FROM eventos_seguridad
        {where_clause}
        ORDER BY id DESC
        LIMIT 200
        """,
        parameters,
    ).fetchall()
    summary = db.execute(
        f"""
        SELECT
            COUNT(*) AS total,
            COALESCE(SUM(CASE WHEN nivel = 'DEBUG' THEN 1 ELSE 0 END), 0) AS debug,
            COALESCE(SUM(CASE WHEN nivel = 'INFO' THEN 1 ELSE 0 END), 0) AS info,
            COALESCE(SUM(CASE WHEN nivel = 'WARNING' THEN 1 ELSE 0 END), 0)
                AS warning,
            COALESCE(SUM(CASE WHEN nivel = 'ERROR' THEN 1 ELSE 0 END), 0) AS error
        FROM eventos_seguridad
        {where_clause}
        """,
        parameters,
    ).fetchone()

    active_filters = [name for name, value in filters.items() if value]
    register_security_event(
        session["usuario"],
        "CONSULTA_LOGS_BASE_DATOS",
        "INFO",
        (
            "Consulta del reporte general de logs; "
            f"filtros={','.join(active_filters) or 'ninguno'}; ip={client_ip()}"
        ),
    )

    return render_template(
        "reporte_logs.html",
        eventos=events,
        resumen=summary,
        filtros=filters,
        niveles=allowed_levels,
        usuarios=users,
        nombres_evento=event_names,
    )


@app.route("/auditoria")
@roles_required("administrador")
def audit_log():
    db = get_db()
    changes = db.execute(
        """
        SELECT
            id,
            fecha_hora,
            usuario_actor,
            usuario_afectado,
            campo_modificado,
            valor_anterior,
            valor_nuevo,
            direccion_ip
        FROM auditoria_cambios
        ORDER BY id DESC
        LIMIT 200
        """
    ).fetchall()
    summary = db.execute(
        """
        SELECT
            COUNT(*) AS total,
            COUNT(DISTINCT usuario_actor) AS actores,
            COUNT(DISTINCT usuario_afectado) AS usuarios_afectados,
            MAX(fecha_hora) AS ultimo_cambio
        FROM auditoria_cambios
        """
    ).fetchone()

    register_security_event(
        session["usuario"],
        "CONSULTA_BITACORA_AUDITORIA",
        "INFO",
        f"Consulta de bitácora de cambios; ip={client_ip()}",
    )

    return render_template(
        "auditoria.html",
        cambios=changes,
        resumen=summary,
    )


@app.errorhandler(500)
def internal_server_error(error):
    original_error = getattr(error, "original_exception", None)
    error_type = type(original_error or error).__name__

    try:
        get_db().rollback()
        register_security_event(
            session.get("usuario", "anonimo"),
            "ERROR_INTERNO_APLICACION",
            "ERROR",
            f"ruta={request.path}; tipo={error_type}; ip={client_ip()}",
        )
    except Exception:
        app.logger.exception("No fue posible persistir el evento de error.")

    return render_template("500.html"), 500
