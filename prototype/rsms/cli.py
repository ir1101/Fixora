"""Command-line helpers for the shop PC: demo data, passwords and the backup (NFR3)."""
import os
import shutil
from datetime import timedelta

import click
from flask import current_app
from flask.cli import with_appcontext

from .data_access import db, staff_dao
from .services import (auth_service, clock, job_service, parts_service, quote_service,
                       settings, staff_service, status_service)
from .services.errors import ValidationError


@click.command("seed-demo")
@with_appcontext
def seed_demo_command():
    """Add sample suppliers, parts and jobs for demonstrations.

    The jobs go through the Increment 2 flow: a quote is sent, the customer's answer recorded,
    and the parts reserved, so the quote, parts and bill pages all have something to show.
    """
    people = {s["role"]: s for s in staff_service.list_staff()}
    owner, desk = people["Owner"], people["Front desk"]
    tech = staff_service.list_technicians()[0]
    if not settings.get_settings()["shop_gstin"]:
        # A made-up GSTIN in the right format, so a demonstration bill can be issued.
        settings.save_shop_details({**settings.get_settings(), "shop_gstin": "36ABCDE1234F1Z5",
                                    "diagnosis_charge": "200.00"})
        click.echo("Demo GSTIN 36ABCDE1234F1Z5 set: change it in Settings before real use.")

    def soon(days):
        return (clock.today() + timedelta(days=days)).isoformat()

    spares = parts_service.save_supplier({"supplier_name": "Lamington Spares",
                                          "phone": "9820012345"}, owner)
    laptop = parts_service.save_supplier({"supplier_name": "Nehru Place Laptop Parts",
                                          "phone": "9810054321"}, owner)
    parts = {}
    for name, supplier, hsn, price, stock, level in [
            ("Screen, Galaxy A54", spares, "85177900", "2500", 3, 1),
            ("Battery, iPhone 13", spares, "85076000", "1800", 2, 1),
            ("Charging port, USB-C", spares, "85177900", "350", 1, 2),
            ("Keyboard, ThinkPad E14", laptop, "84733020", "2200", 0, 1),
            ("Fan, ThinkPad E14", laptop, "84733020", "950", 4, 1)]:
        parts[name] = parts_service.save_part(
            {"part_name": name, "supplier_id": str(supplier["supplier_id"]), "hsn_code": hsn,
             "unit_price": price, "stock_quantity": str(stock), "reorder_level": str(level)},
            owner)

    samples = [
        ({"name": "Anita Rao", "phone": "9876543210", "device_type": "Phone", "brand": "Samsung",
          "model": "Galaxy A54", "fault_description": "Cracked screen, touch not working",
          "promised_date": soon(2)}, ("Screen, Galaxy A54", "500", "By phone"), []),
        ({"name": "Ravi Kumar", "phone": "9123456780", "device_type": "Laptop", "brand": "Lenovo",
          "model": "ThinkPad E14", "fault_description": "Several keys not responding",
          "promised_date": soon(4)}, ("Keyboard, ThinkPad E14", "400", "In person"), []),
        ({"name": "Meena Shah", "phone": "9000011111", "device_type": "Phone", "brand": "Apple",
          "model": "iPhone 13", "fault_description": "Battery drains within two hours",
          "promised_date": soon(1)}, ("Battery, iPhone 13", "300", "On WhatsApp"),
         ["Testing", "Ready for pickup"]),
        ({"name": "Joseph D'Souza", "phone": "9988776655", "device_type": "Tablet",
          "brand": "Xiaomi", "model": "Pad 6", "fault_description": "Does not charge",
          "promised_date": soon(5)}, None, []),
    ]
    for form, quote, then in samples:
        job = job_service.create_job(
            {**form, "assigned_technician_id": str(tech["staff_id"]) if quote else ""},
            desk["staff_id"])
        if quote is None:
            continue
        part, labour, how = quote
        status_service.request_change(job["job_id"], "Diagnosing", tech["staff_id"])
        quote_service.save_quote(job["job_id"], {"part_0": str(parts[part]["part_id"]),
                                                 "qty_0": "1", "labour_charge": labour},
                                 tech, send=True)
        quote_service.record_decision(job["job_id"], "Approved", how, "", desk)
        for to in then:
            status_service.request_change(job["job_id"], to, tech["staff_id"])
    click.echo(f"Added {len(samples)} sample jobs, {len(parts)} parts and 2 suppliers.")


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
