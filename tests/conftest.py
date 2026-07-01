"""
Shared pytest fixtures. Uses an in-memory SQLite DB for fast, isolated tests
instead of requiring a live Postgres instance.
"""
import pytest
from app import create_app
from app.extensions import db as _db


@pytest.fixture()
def app():
    test_config = {
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
    }
    flask_app = create_app(config_object=test_config)

    yield flask_app

    with flask_app.app_context():
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def db(app):
    with app.app_context():
        yield _db

