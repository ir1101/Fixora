"""Command-line helpers for the shop PC: demo data, passwords and the backup (NFR3)."""
import os
import shutil
from datetime import timedelta

import click
from flask import current_app
from flask.cli import with_appcontext

from .data_access import db, staff_dao
from .services import auth_service, clock, job_service, staff_service, status_service
from .services.errors import ValidationError


@click.command("seed-demo")
@with_appcontext
def seed_demo_command():
    """Add a few sample jobs for demonstrations."""
    staff = {s["role"]: s["staff_id"] for s in staff_service.list_staff()}
    tech = staff_service.list_technicians()[0]["staff_id"]

    def soon(days):
        return (clock.today() + timedelta(days=days)).isoformat()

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
          "brand": "Xiaomi", "model": "Pad 6", "fault_description": "Does not charge",
          "promised_date": soon(5)}, []),
    ]
    for form, path in samples:
        job = job_service.create_job({**form, "assigned_technician_id": str(tech) if path else ""},
                                     staff["Front desk"])
        for to in path:
            status_service.change_status(job["job_id"], to, tech)
    click.echo(f"Added {len(samples)} sample jobs.")


@click.command("set-password")
@click.argument("username")
@with_appcontext
def set_password_command(username):
    """Set a staff member's password, for example the owner's after installing."""
    staff = staff_dao.get_by_username(username)
    if staff is None:
        raise click.ClickException(f"No staff member has the username {username}.")
    password = click.prompt("New password", hide_input=True, confirmation_prompt=True)
    try:
        auth_service.set_password(staff["staff_id"], password)
    except ValidationError as exc:
        raise click.ClickException(" ".join(exc.errors.values()))
    click.echo(f"Password set for {staff['name']} ({staff['username']}).")


@click.command("backup")
@click.option("--to", "folder", default=None,
              help="Folder for the backup, for example a USB drive. Default: instance/backups.")
@with_appcontext
def backup_command(folder):
    """Copy the database and settings to a dated backup (NFR3).

    To restore, stop RSMS and copy the backup over instance/rsms.sqlite (and settings.json).
    """
    folder = folder or os.path.join(current_app.instance_path, "backups")
    os.makedirs(folder, exist_ok=True)
    stamp = clock.now().strftime("%Y-%m-%d-%H%M%S")
    target = os.path.join(folder, f"rsms-{stamp}.sqlite")
    db.backup_to(target)
    settings_file = current_app.config["SETTINGS_FILE"]
    if os.path.exists(settings_file):
        shutil.copy2(settings_file, os.path.join(folder, f"settings-{stamp}.json"))
    click.echo(f"Backup saved: {target}")


def init_app(app):
    """Register the service-level commands with the app."""
    app.cli.add_command(seed_demo_command)
    app.cli.add_command(set_password_command)
    app.cli.add_command(backup_command)
