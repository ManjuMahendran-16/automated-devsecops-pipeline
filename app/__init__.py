"""
Application factory for the Automated DevSecOps Pipeline demo service.
"""
import os
from flask import Flask
from app.extensions import db


def create_app(config_object=None):
    app = Flask(__name__)

    # ---- Configuration ----
    database_url = os.environ.get(
        "DATABASE_URL",
        "postgresql://devsecops:devsecops@localhost:5432/devsecops_db",
    )
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)

    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-change-me"),
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        APP_VERSION=os.environ.get("APP_VERSION", "1.0.0"),
        APP_ENV=os.environ.get("APP_ENV", "development"),
    )

    if config_object:
        app.config.update(config_object)

    db.init_app(app)

    from app.routes import main_bp
    app.register_blueprint(main_bp)

    with app.app_context():
        _create_all_race_safe()
        from app.seed import seed_if_empty
        seed_if_empty()

    return app


def _create_all_race_safe():
    """
    db.create_all() is not safe to run from multiple gunicorn worker
    processes at the same time — two workers can both see "table missing"
    and race to CREATE TABLE, which Postgres rejects with a duplicate-key
    error on its internal catalog. That's harmless (the table still ends
    up created by whichever worker won), so we simply retry on conflict.
    """
    from sqlalchemy.exc import IntegrityError, OperationalError
    import time

    for attempt in range(5):
        try:
            db.create_all()
            return
        except (IntegrityError, OperationalError):
            db.session.rollback()
            time.sleep(0.5 * (attempt + 1))
    db.create_all()
