import sqlite3
from pathlib import Path

import click
from flask import current_app, g
from werkzeug.security import generate_password_hash


def get_db():
    if "db" not in g:
        database_path = Path(current_app.config["DATABASE"])
        database_path.parent.mkdir(parents=True, exist_ok=True)

        g.db = sqlite3.connect(database_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


def close_db(_error=None):
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():
    db = get_db()

    with current_app.open_resource("schema.sql") as schema:
        db.executescript(schema.read().decode("utf-8"))

    initial_accounts = (
        (
            current_app.config["INITIAL_ADMIN_USER"],
            current_app.config["INITIAL_ADMIN_PASSWORD"],
            "administrador",
        ),
        (
            current_app.config["INITIAL_REGULAR_USER"],
            current_app.config["INITIAL_REGULAR_PASSWORD"],
            "usuario",
        ),
        (
            current_app.config["INITIAL_GUEST_USER"],
            current_app.config["INITIAL_GUEST_PASSWORD"],
            "invitado",
        ),
    )

    for username, password, role in initial_accounts:
        existing_user = db.execute(
            "SELECT id FROM usuarios WHERE usuario = ?",
            (username,),
        ).fetchone()

        if existing_user is None:
            db.execute(
                """
                INSERT INTO usuarios (usuario, password_hash, rol)
                VALUES (?, ?, ?)
                """,
                (username, generate_password_hash(password), role),
            )

    db.execute(
        """
        INSERT INTO perfiles_usuario (usuario_id, nombre, correo, telefono)
        SELECT id, usuario, '', ''
        FROM usuarios
        WHERE NOT EXISTS (
            SELECT 1
            FROM perfiles_usuario
            WHERE perfiles_usuario.usuario_id = usuarios.id
        )
        """
    )

    db.commit()


@click.command("init-db")
def init_db_command():
    init_db()
    click.echo("Base de datos inicializada.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
