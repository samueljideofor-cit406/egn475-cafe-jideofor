from app import app
from db import get_db

with app.app_context():
    db = get_db()

    columns = db.execute(
        "PRAGMA table_info(orders)"
    ).fetchall()

    if "user_id" not in [column["name"] for column in columns]:
        db.execute("""
            ALTER TABLE orders
            ADD COLUMN user_id INTEGER REFERENCES users(id)
        """)

    db.commit()
    print("Orders database updated successfully!")
