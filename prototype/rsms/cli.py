"""Command-line helpers that work through the service layer."""
from datetime import timedelta

import click
from flask.cli import with_appcontext

from .services import clock, job_service, staff_service, status_service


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
        job = job_service.create_job(form, staff["Front desk"])
        for i, to in enumerate(path):
            status_service.change_status(
                job["job_id"], to, tech, technician_id=tech if i == 0 else None)
    click.echo(f"Added {len(samples)} sample jobs.")


def init_app(app):
    """Register the service-level commands with the app."""
    app.cli.add_command(seed_demo_command)
