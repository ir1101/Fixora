"""Database connection, schema creation and seed data."""
import re
import secrets
import sqlite3
from contextlib import contextmanager
from importlib import resources

import click
from flask import current_app, g
from werkzeug.security import generate_password_hash

SEED_STAFF = [
    ("Shop owner", "owner", "Owner", None),
    ("Front desk", "frontdesk", "Front desk", None),
    ("Technician 1", "tech1", "Technician", "Phones, screens, batteries"),
    ("Technician 2", "tech2", "Technician", "Laptops, keyboards, boards"),
]


def get_db():
    """Return the connection for this request, opening it if needed."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    """Close the connection at the end of the request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


@contextmanager
def transaction():
    """Commit everything done inside the block, or roll it all back on an error.

    BEGIN IMMEDIATE takes the write lock at the start, so two staff saving at the same moment
    cannot both read the same next job number or the same old status. A block inside another
    block (sending a quote also changes the job's status) joins the outer one: only the
    outermost block commits, so an error anywhere stores nothing (NFR5).
    """
    db = get_db()
    depth = g.get("transaction_depth", 0)
    if depth:
        g.transaction_depth = depth + 1
        try:
            yield db
        finally:
            g.transaction_depth = depth
        return
    if not db.in_transaction:
        db.execute("BEGIN IMMEDIATE")
    g.transaction_depth = 1
    try:
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        g.transaction_depth = 0


def init_db():
    """Create the tables and add the seed staff accounts."""
    db = get_db()
    schema = resources.files("rsms.data_access").joinpath("schema.sql").read_text(encoding="utf-8")
    db.executescript(schema)
    for name, username, role, skills in SEED_STAFF:
        # Each account starts with an unusable random password; the owner's is set with
        # "flask --app rsms set-password owner", and the owner sets the others (FR1).
        db.execute(
            "INSERT INTO Staff (name, username, password_hash, role, skills)"
            " VALUES (?, ?, ?, ?, ?)",
            (name, username, generate_password_hash(
                secrets.token_urlsafe(16), method=current_app.config["PASSWORD_HASH_METHOD"]),
             role, skills),
        )
    db.commit()


_CREATE_RE = re.compile(
    r"^CREATE\s+(?:UNIQUE\s+)?(TABLE|INDEX|TRIGGER)\s+(\w+)", re.IGNORECASE)


def _schema_statements():
    """Yield each complete statement of schema.sql, keeping a trigger's body in one piece."""
    schema = resources.files("rsms.data_access").joinpath("schema.sql").read_text(encoding="utf-8")
    buffer = ""
    for line in schema.splitlines(keepends=True):
        if not buffer and (not line.strip() or line.lstrip().startswith("--")):
            continue
        buffer += line
        if sqlite3.complete_statement(buffer):
            yield buffer.strip()
            buffer = ""


def upgrade_db():
    """Add any table, index or trigger in schema.sql that the database does not have yet.

    A database made by Increment 1 gets the Increment 2 tables this way when the shop moves to
    the new version. Nothing is dropped and no row is changed. Returns the names added.
    """
    db = get_db()
    present = {row[0] for row in db.execute("SELECT name FROM sqlite_master")}
    added = []
    for statement in _schema_statements():
        match = _CREATE_RE.match(statement)
        if match and match.group(2) not in present:
            db.execute(statement)
            added.append(match.group(2))
    db.commit()
    return added


def backup_to(path):
    """Copy the whole database to `path` with SQLite's online backup (NFR3).

    The copy is consistent even if a member of staff saves a job while it runs.
    """
    target = sqlite3.connect(path)
    try:
        get_db().backup(target)
    finally:
        target.close()


def database_exists():
    """Return True when the Staff table is present."""
    row = get_db().execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'Staff'"
    ).fetchone()
    return row is not None


@click.command("init-db")
def init_db_command():
    """Delete all data and create a fresh database."""
    init_db()
    click.echo("Database created.")


def init_app(app):
    """Register the database hooks and commands with the app."""
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
