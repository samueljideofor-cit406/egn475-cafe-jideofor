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


def test_create_order(customer_client, app):
    response = customer_client.post(
        "/order/new", data=VALID_FORM
    )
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


def test_order_redirect(customer_client):
    response = customer_client.post(
        "/order/new", data=VALID_FORM
    )
    assert response.status_code == 302
    assert response.headers["Location"] == "/orders"


def test_kitchen_page(staff_client):
    response = staff_client.get("/kitchen")
    assert response.status_code == 200
    assert b"Maria Rodriguez" in response.data


# EDGE CASE (mine): Reject names containing only spaces.
def test_blank_name_rejected(customer_client, app):
    bad = {**VALID_FORM, "customer": "   "}
    response = customer_client.post("/order/new", data=bad)

    assert response.status_code == 200
    assert b"Customer name is required." in response.data

    with app.app_context():
        count = get_db().execute(
            "SELECT COUNT(*) FROM orders"
        ).fetchone()[0]
        assert count == 4


# EDGE CASE (mine): Quantity cannot be zero.
def test_zero_quantity_rejected(customer_client, app):
    bad = {**VALID_FORM, "quantity": "0"}
    response = customer_client.post("/order/new", data=bad)

    assert response.status_code == 200
    assert b"Quantity must be between 1 and 20." in response.data

    with app.app_context():
        count = get_db().execute(
            "SELECT COUNT(*) FROM orders"
        ).fetchone()[0]
        assert count == 4


# EDGE CASE (mine): Unavailable items cannot be ordered.
def test_unavailable_item_rejected(customer_client, app):
    with app.app_context():
        db = get_db()
        db.execute(
            "UPDATE menu_items SET available = 0 WHERE id = 1"
        )
        db.commit()

    response = customer_client.post(
        "/order/new", data=VALID_FORM
    )

    assert response.status_code == 200
    assert b"Please select a valid menu item." in response.data

    with app.app_context():
        count = get_db().execute(
            "SELECT COUNT(*) FROM orders"
        ).fetchone()[0]
        assert count == 4


# EDGE CASE (mine): Order status cannot move backward.
def test_invalid_status_change(staff_client, app):
    response = staff_client.post(
        "/orders/3/status",
        data={"status": "received"}
    )

    assert response.status_code == 302

    with app.app_context():
        order = get_db().execute(
            "SELECT status FROM orders WHERE id = 3"
        ).fetchone()

        assert order["status"] == "ready"


# EDGE CASE (mine): Customers cannot access staff pages.
def test_customer_cannot_access_kitchen(customer_client):
    response = customer_client.get("/kitchen")
    assert response.status_code == 403


# EDGE CASE (mine): Logged-out users cannot place orders.
def test_logged_out_order_rejected(client, app):
    response = client.post("/order/new", data=VALID_FORM)

    assert response.status_code == 302
    assert response.headers["Location"] == "/login"

    with app.app_context():
        count = get_db().execute(
            "SELECT COUNT(*) FROM orders"
        ).fetchone()[0]
        assert count == 4
# REGRESSION TEST: Fix #1 - Menu item creation crash
def test_create_item_page(staff_client):
    response = staff_client.get("/items/new")
    assert response.status_code == 200
    assert b"Create Menu Item" in response.data
    # REGRESSION TEST: Fix #2 - Unauthorized admin access
def test_customer_cannot_access_admin(customer_client):
    response = customer_client.get("/admin")
    assert response.status_code == 403


def test_logged_out_cannot_access_admin(client):
    response = client.get("/admin")
    assert response.status_code == 302
    assert response.headers["Location"] == "/login"


def test_staff_can_access_admin(staff_client):
    response = staff_client.get("/admin")
    assert response.status_code == 200
# REGRESSION TEST: Fix #4 - Customer order privacy
def test_customer_only_sees_own_orders(customer_client):
    response = customer_client.post(
        "/order/new",
        data={**VALID_FORM, "customer": "Privacy Test Customer"}
    )
    assert response.status_code == 302

    response = customer_client.get("/orders")

    assert response.status_code == 200
    assert b"Privacy Test Customer" in response.data
    assert b"Maria Rodriguez" not in response.data
    assert b"Carlos Martinez" not in response.data


# REGRESSION TEST: Staff can view all orders
def test_staff_can_view_all_orders(staff_client):
    response = staff_client.get("/orders")

    assert response.status_code == 200
    assert b"Maria Rodriguez" in response.data
    assert b"Carlos Martinez" in response.data


# REGRESSION TEST: Order history requires login
def test_logged_out_cannot_view_orders(client):
    response = client.get("/orders")

    assert response.status_code == 302
    assert response.headers["Location"] == "/login"
# Prevent customers from deleting menu items
def test_customer_cannot_delete_item(customer_client):
    response = customer_client.post("/items/1/delete")
    assert response.status_code == 403


# Prevent customers from changing order status
def test_customer_cannot_update_status(customer_client):
    response = customer_client.post(
        "/orders/1/status",
        data={"status": "preparing"}
    )
    assert response.status_code == 403
