import pytest
from app import app as flask_app
from db import init_db


@pytest.fixture
def app(tmp_path):
    original_config = flask_app.config.copy()

    flask_app.config.update(
        TESTING=True,
        DATABASE=str(tmp_path / "test.sqlite")
    )

    try:
        with flask_app.app_context():
            init_db()

        yield flask_app
    finally:
        flask_app.config.update(original_config)


@pytest.fixture
def client(app):
    return app.test_client()