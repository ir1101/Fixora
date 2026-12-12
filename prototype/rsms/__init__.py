"""RSMS core prototype (Increment 1): create a job card, update its status, search jobs."""
import os

from flask import Flask


def create_app(test_config=None):
    """Build and configure the Flask application."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("RSMS_SECRET_KEY") or os.urandom(24),
        DATABASE=os.path.join(app.instance_path, "rsms.sqlite"),
        # Printed on the receipt; each shop sets its own name.
        SHOP_NAME=os.environ.get("RSMS_SHOP_NAME") or "Repair shop",
        PASSWORD_HASH_METHOD="scrypt",
    )
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    from .data_access import db
    db.init_app(app)
    with app.app_context():
        if not db.database_exists():
            db.init_db()

    from . import cli
    cli.init_app(app)

    from .routes import jobs, staff
    app.register_blueprint(staff.bp)
    app.register_blueprint(jobs.bp)
    return app
