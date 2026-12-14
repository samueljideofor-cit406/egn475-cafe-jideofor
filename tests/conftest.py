import pytest
from werkzeug.security import generate_password_hash
from app import app as flask_app
from db import init_db, get_db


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
            db = get_db()

            db.executemany(
                """INSERT INTO users
                   (username, password_hash, role)
                   VALUES (?, ?, ?)""",
                [
                    (
                        "customer",
                        generate_password_hash("test-pass"),
                        "customer"
                    ),
                    (
                        "staff",
                        generate_password_hash("test-pass"),
                        "staff"
                    )
                ]
            )

            db.commit()

        yield flask_app

    finally:
        flask_app.config.update(original_config)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def customer_client(client):
    response = client.post("/login", data={
        "username": "customer",
        "password": "test-pass"
    })
    assert response.status_code == 302
    with client.session_transaction() as session:
        assert session.get("role") == "customer"
    return client


@pytest.fixture
def staff_client(client):
    response = client.post("/login", data={
        "username": "staff",
        "password": "test-pass"
    })
    assert response.status_code == 302
    with client.session_transaction() as session:
        assert session.get("role") == "staff"
    return client
