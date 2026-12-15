from app import app
from db import get_db
from werkzeug.security import generate_password_hash

with app.app_context():
    db = get_db()

    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL
                CHECK (role IN ('customer', 'staff'))
        )
    """)

    for username, role in [
        ("customer", "customer"),
        ("staff", "staff")
    ]:
        db.execute("""
            INSERT OR IGNORE INTO users
            (username, password_hash, role)
            VALUES (?, ?, ?)
        """, (
            username,
            generate_password_hash("test-pass"),
            role
        ))

    db.commit()

    print("Database updated successfully!")
