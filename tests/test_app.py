from db import get_db

VALID_FORM = {
    "customer": "Test Customer",
    "item": "1",
    "quantity": "2",
    "notes": "No sugar"
}


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200


def test_menu_page(client):
    response = client.get("/menu")
    assert response.status_code == 200
    assert b"Cuban Espresso" in response.data


def test_create_order(client, app):
    response = client.post("/order/new", data=VALID_FORM)
    assert response.status_code == 302

    with app.app_context():
        order = get_db().execute(
            "SELECT * FROM orders WHERE customer = ?",
            ("Test Customer",)
        ).fetchone()

        assert order is not None
        assert order["status"] == "received"

        item = get_db().execute(
            "SELECT * FROM order_items WHERE order_id = ?",
            (order["id"],)
        ).fetchone()

        assert item is not None
        assert item["quantity"] == 2
        assert item["item_id"] == 1


def test_order_redirect(client):
    response = client.post("/order/new", data=VALID_FORM)
    assert response.status_code == 302
    assert response.headers["Location"] == "/orders"


def test_kitchen_page(client):
    response = client.get("/kitchen")
    assert response.status_code == 200
    assert b"Maria Rodriguez" in response.data
# EDGE CASE (mine): A customer name cannot contain only spaces.
def test_blank_name_rejected(client, app):
    bad = {**VALID_FORM, "customer": "   "}
    response = client.post("/order/new", data=bad)

    assert response.status_code == 200
    assert b"Customer name is required." in response.data

    with app.app_context():
        count = get_db().execute(
            "SELECT COUNT(*) FROM orders"
        ).fetchone()[0]
        assert count == 4


# EDGE CASE (mine): Customers cannot order zero items.
def test_zero_quantity_rejected(client, app):
    bad = {**VALID_FORM, "quantity": "0"}
    response = client.post("/order/new", data=bad)

    assert response.status_code == 200
    assert b"Quantity must be between 1 and 20." in response.data

    with app.app_context():
        count = get_db().execute(
            "SELECT COUNT(*) FROM orders"
        ).fetchone()[0]
        assert count == 4


# EDGE CASE (mine): Unavailable items cannot be ordered.
def test_unavailable_item_rejected(client, app):
    with app.app_context():
        db = get_db()
        db.execute(
            "UPDATE menu_items SET available = 0 WHERE id = 1"
        )
        db.commit()

    response = client.post("/order/new", data=VALID_FORM)

    assert response.status_code == 200
    assert b"Please select a valid menu item." in response.data

    with app.app_context():
        count = get_db().execute(
            "SELECT COUNT(*) FROM orders"
        ).fetchone()[0]
        assert count == 4


# EDGE CASE (mine): Orders cannot move backward in status.
def test_invalid_status_change(client, app):
    response = client.post(
        "/orders/3/status",
        data={"status": "received"}
    )

    assert response.status_code == 302

    with app.app_context():
        order = get_db().execute(
            "SELECT status FROM orders WHERE id = 3"
        ).fetchone()

        assert order["status"] == "ready"
