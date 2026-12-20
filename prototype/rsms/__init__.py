"""RSMS prototype. Increment 1: log in, create a job card, assign a technician, update status,
search jobs. Increment 2: quotes, parts stock and reorder lists, bills."""
import os
from datetime import timedelta

from flask import Flask


def create_app(test_config=None):
    """Build and configure the Flask application."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("RSMS_SECRET_KEY") or os.urandom(24),
        DATABASE=os.path.join(app.instance_path, "rsms.sqlite"),
        # The shop's details and rates (services/settings.py); the owner edits them.
        SETTINGS_FILE=os.path.join(app.instance_path, "settings.json"),
        PASSWORD_HASH_METHOD="scrypt",
        # The session cookie: not readable by scripts, not sent by other sites' forms (NFR4).
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(hours=12),
    )
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    from .data_access import db
    db.init_app(app)
    with app.app_context():
        if not db.database_exists():
            db.init_db()
        else:
            db.upgrade_db()     # an Increment 1 database gets the Increment 2 tables

    from . import cli
    cli.init_app(app)

    from . import routes
    from .routes import auth, bills, jobs, parts, quotes, staff
    routes.init_app(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(staff.bp)
    app.register_blueprint(jobs.bp)
    app.register_blueprint(quotes.bp)
    app.register_blueprint(parts.bp)
    app.register_blueprint(bills.bp)
    return app
