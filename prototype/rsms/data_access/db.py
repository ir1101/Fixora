"""Database connection, schema creation and seed data."""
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
    """Commit everything done inside the block, or roll it all back on an error."""
    db = get_db()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise


def init_db():
    """Create the tables and add the seed staff accounts."""
    db = get_db()
    schema = resources.files("rsms.data_access").joinpath("schema.sql").read_text(encoding="utf-8")
    db.executescript(schema)
    for name, username, role, skills in SEED_STAFF:
        # Login (FR1) is not in the prototype, so each account gets an unusable random password.
        db.execute(
            "INSERT INTO Staff (name, username, password_hash, role, skills)"
            " VALUES (?, ?, ?, ?, ?)",
            (name, username, generate_password_hash(
                secrets.token_urlsafe(16), method=current_app.config["PASSWORD_HASH_METHOD"]),
             role, skills),
        )
    db.commit()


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


@click.command("seed-demo")
def seed_demo_command():
    """Add a few sample jobs for demonstrations."""
    from datetime import timedelta
    from ..services import clock, job_service, status_service

    staff = {r["role"]: r["staff_id"] for r in get_db().execute("SELECT staff_id, role FROM Staff")}
    tech = get_db().execute("SELECT staff_id FROM Staff WHERE role = 'Technician'").fetchone()[0]
    soon = lambda days: (clock.today() + timedelta(days=days)).isoformat()
    samples = [
        ({"name": "Anita Rao", "phone": "9876543210", "device_type": "Phone", "brand": "Samsung",
          "model": "Galaxy A54", "fault_description": "Cracked screen, touch not working",
          "promised_date": soon(2)}, ["Diagnosing", "Quote sent", "In repair"]),
        ({"name": "Ravi Kumar", "phone": "9123456780", "device_type": "Laptop", "brand": "Lenovo",
          "model": "ThinkPad E14", "fault_description": "Several keys not responding",
          "promised_date": soon(4)}, ["Diagnosing", "Quote sent", "Awaiting parts"]),
        ({"name": "Meena Shah", "phone": "9000011111", "device_type": "Phone", "brand": "Apple",
          "model": "iPhone 13", "fault_description": "Battery drains within two hours",
          "promised_date": soon(1)},
         ["Diagnosing", "Quote sent", "In repair", "Testing", "Ready for pickup"]),
        ({"name": "Joseph D'Souza", "phone": "9988776655", "device_type": "Tablet",
          "brand": "Xiaomi",
          "model": "Pad 6", "fault_description": "Does not charge", "promised_date": soon(5)}, []),
    ]
    for form, path in samples:
        job = job_service.create_job(form, staff["Front desk"])
        for i, to in enumerate(path):
            status_service.change_status(
                job["job_id"], to, tech, technician_id=tech if i == 0 else None)
    click.echo(f"Added {len(samples)} sample jobs.")


def init_app(app):
    """Register the database hooks and commands with the app."""
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_demo_command)
