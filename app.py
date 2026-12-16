from functools import wraps
from flask import session
from werkzeug.security import generate_password_hash, check_password_hash
# I import Flask so I can build a web application.
from flask import Flask
# I create my application and give Flask the current module name.
app = Flask(__name__)
# I tell Flask to use this function when someone visits the home page.
@app.route("/")
# I define the function that handles requests to the home page.
def home():
# I send a welcome message back to the visitor.
    return "Welcome to Bella Vista Cafe"
# I tell Flask to use the next function for the about page.
@app.route("/about")
# I define the function that handles requests to the about page.
def about():
# I return a short description of the cafe to the visitor.
    return "Bella Vista Cafe is a friendly neighborhood cafe serving coffee and fresh pastries."


import os

from flask import (
    Flask,
    render_template,
    abort,
    request,
    redirect,
    url_for,
    flash
)

from db import get_db, init_app

app = Flask(__name__)

# Application configuration
app.config["SECRET_KEY"] = "cafe-development-key"

app.config["DATABASE"] = os.path.join(
    app.instance_path, "cafe.sqlite"
)

# Create the instance folder
os.makedirs(app.instance_path, exist_ok=True)

# Connect the database to Flask
init_app(app)
def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped_view


def staff_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))

        if session.get("role") != "staff":
            abort(403)

        return view(*args, **kwargs)

    return wrapped_view

CATEGORIES = [
    "Hot Drinks",
    "Bakery",
    "Snacks",
    "Sandwiches"
]

NEXT_STATUS = {
    "received": "preparing",
    "preparing": "ready",
    "ready": "picked up"
}


def validate_item(name, price_cents, category):
    errors = []

    if not name.strip():
        errors.append("Item name is required.")

    if len(name) > 50:
        errors.append("Item name cannot exceed 50 characters.")

    if price_cents is None or not 1 <= price_cents <= 5000:
        errors.append("Price must be between $0.01 and $50.00.")

    if category not in CATEGORIES:
        errors.append("Please select a valid category.")

    return errors



# Sample menu items
SAMPLE_ITEMS = [
    {
        "id": 1,
        "name": "Café con leche",
        "category": "Hot Drinks",
        "price_cents": 350
    },
    {
        "id": 2,
        "name": "Cuban Espresso",
        "category": "Hot Drinks",
        "price_cents": 250
    },
    {
        "id": 3,
        "name": "Guava Pastry",
        "category": "Bakery",
        "price_cents": 300
    },
    {
        "id": 4,
        "name": "Ham Croquette",
        "category": "Snacks",
        "price_cents": 200
    },
    {
        "id": 5,
        "name": "Cuban Sandwich",
        "category": "Sandwiches",
        "price_cents": 850
    },
    {
        "id": 6,
        "name": "Chicken Empanada",
        "category": "Snacks",
        "price_cents": 450
    }
]

# Sample customer orders
SAMPLE_ORDERS = [
    {
        "id": 101,
        "customer": "Maria Rodriguez",
        "items": "Café con leche, Guava Pastry",
        "total_cents": 650,
        "status": "Received",
        "date": "2026-11-26"
    },
    {
        "id": 102,
        "customer": "Carlos Martinez",
        "items": "Cuban Sandwich, Cuban Espresso",
        "total_cents": 1100,
        "status": "Preparing",
        "date": "2026-11-26"
    },
    {
        "id": 103,
        "customer": "Ana Lopez",
        "items": "Chicken Empanada, Ham Croquette",
        "total_cents": 650,
        "status": "Ready",
        "date": "2026-11-26"
    },
    {
        "id": 104,
        "customer": "Daniel Garcia",
        "items": "Cuban Sandwich",
        "total_cents": 850,
        "status": "Picked Up",
        "date": "2026-11-25"
    }
]

# Home page
@app.route("/")
def index():
    return render_template("index.html")


# Menu page

@app.route("/menu")
def menu():
    items = get_db().execute(
        "SELECT * FROM menu_items WHERE available = 1"
    ).fetchall()

    return render_template("menu.html", items=items)



# Individual item detail

@app.route("/menu/<int:item_id>")
def item_detail(item_id):
    item = get_db().execute(
        "SELECT * FROM menu_items WHERE id = ? AND available = 1",
        (item_id,)
    ).fetchone()

    if item is None:
        abort(404)

    return render_template("item.html", item=item)

    abort(404)


# Place an order

@app.route("/order/new", methods=["GET", "POST"])
@login_required
def new_order():
    db = get_db()

    items = db.execute(
        "SELECT * FROM menu_items WHERE available = 1"
    ).fetchall()

    errors = []

    if request.method == "POST":
        customer = request.form.get("customer", "").strip()
        item_id = request.form.get("item", type=int)
        quantity = request.form.get("quantity", type=int)
        notes = request.form.get("notes", "").strip()

        # Validate customer name
        if not customer:
            errors.append("Customer name is required.")

        # Validate quantity
        if quantity is None or not 1 <= quantity <= 20:
            errors.append("Quantity must be between 1 and 20.")

        # Validate selected menu item
        item = db.execute(
            "SELECT * FROM menu_items WHERE id = ? AND available = 1",
            (item_id,)
        ).fetchone()

        if item is None:
            errors.append("Please select a valid menu item.")

        # Save the order if there are no errors
        if not errors:
            cursor = db.execute(
    """INSERT INTO orders
       (customer, notes, user_id)
       VALUES (?, ?, ?)""",
    (customer, notes, session["user_id"])
)

            order_id = cursor.lastrowid

            db.execute(
                """INSERT INTO order_items
                   (order_id, item_id, quantity, price_cents)
                   VALUES (?, ?, ?, ?)""",
                (order_id, item_id, quantity, item["price_cents"])
            )

            db.commit()

            flash("Order placed successfully!")

            return redirect(url_for("orders"))

    return render_template(
        "order.html",
        items=items,
        errors=errors,
        form=request.form
    )



# Kitchen board

@app.route("/kitchen")
@staff_required
def kitchen():
    orders = get_db().execute("""
        SELECT orders.id,
               orders.customer,
               orders.status,
               GROUP_CONCAT(
                   menu_items.name || ' x' || order_items.quantity,
                   ', '
               ) AS items
        FROM orders
        JOIN order_items ON orders.id = order_items.order_id
        JOIN menu_items ON order_items.item_id = menu_items.id
        WHERE orders.status != 'picked up'
        GROUP BY orders.id
        ORDER BY orders.id
    """).fetchall()

    return render_template(
        "kitchen.html",
        orders=orders,
        next_status=NEXT_STATUS
    )


@app.route("/orders")
@login_required
def orders():
    query = """
        SELECT orders.id,
               orders.customer,
               orders.status,
               orders.created_at AS date,
               GROUP_CONCAT(
                   menu_items.name || ' x ' ||
                   order_items.quantity, ', '
               ) AS items,
               SUM(order_items.price_cents *
                   order_items.quantity) AS total_cents
        FROM orders
        JOIN order_items ON orders.id = order_items.order_id
        JOIN menu_items ON order_items.item_id = menu_items.id
    """

    params = ()

    if session.get("role") != "staff":
        query += " WHERE orders.user_id = ?"
        params = (session["user_id"],)

    query += """
        GROUP BY orders.id
        ORDER BY orders.id DESC
    """

    orders = get_db().execute(query, params).fetchall()

    return render_template("history.html", orders=orders)



# Menu administration

@app.route("/admin")
@staff_required
def admin():
    items = get_db().execute(
        "SELECT * FROM menu_items ORDER BY id"
    ).fetchall()

    return render_template("admin.html", items=items)



# Custom 404 error page
@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.route("/items/new", methods=["GET", "POST"])
@staff_required
def create_item():
    errors = []

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "")
        price_cents = request.form.get("price_cents", type=int)

        errors = validate_item(name, price_cents, category)

        if not errors:
            db = get_db()

            db.execute(
                """INSERT INTO menu_items
                   (name, category, price_cents)
                   VALUES (?, ?, ?)""",
                (name, category, price_cents)
            )

            db.commit()
            flash("Menu item created successfully!")

            return redirect(url_for("admin"))

    return render_template(
        "item_form.html",
        heading="Create Menu Item",
        categories=CATEGORIES,
        errors=errors,
        form=request.form
    )



@app.route("/items/<int:item_id>/edit", methods=["GET", "POST"])
@staff_required
def edit_item(item_id):
    db = get_db()

    # Remaining edit_item code goes here

    item = db.execute(
        "SELECT * FROM menu_items WHERE id = ?",
        (item_id,)
    ).fetchone()

    if item is None:
        abort(404)

    errors = []
    form = dict(item)

    if request.method == "POST":
        form = request.form

        name = request.form.get("name", "").strip()
        category = request.form.get("category", "")
        price_cents = request.form.get("price_cents", type=int)

        errors = validate_item(name, price_cents, category)

        if not errors:
            db.execute(
                """UPDATE menu_items
                   SET name = ?, category = ?, price_cents = ?
                   WHERE id = ?""",
                (name, category, price_cents, item_id)
            )

            db.commit()

            flash("Menu item updated successfully!")

            return redirect(url_for("admin"))

    return render_template(
        "item_form.html",
        heading="Edit Menu Item",
        categories=CATEGORIES,
        errors=errors,
        form=form
    )

    errors = []

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "")
        price_cents = request.form.get("price_cents", type=int)

        errors = validate_item(name, price_cents, category)

        if not errors:
            db = get_db()

            db.execute(
                """INSERT INTO menu_items
                   (name, category, price_cents)
                   VALUES (?, ?, ?)""",
                (name, category, price_cents)
            )

            db.commit()

            flash("Menu item created successfully!")

            return redirect(url_for("admin"))

    return render_template(
        "item_form.html",
        heading="Create Menu Item",
        categories=CATEGORIES,
        errors=errors,
        form=request.form
    )

@app.route("/items/<int:item_id>/delete", methods=["POST"])
@staff_required
def delete_item(item_id):
    db = get_db()

    item = db.execute(
        "SELECT * FROM menu_items WHERE id = ?",
        (item_id,)
    ).fetchone()

    if item is None:
        abort(404)

    used = db.execute(
        "SELECT COUNT(*) FROM order_items WHERE item_id = ?",
        (item_id,)
    ).fetchone()[0]

    if used > 0:
        db.execute(
            "UPDATE menu_items SET available = 0 WHERE id = ?",
            (item_id,)
        )

        flash("Item marked unavailable to protect order history.")

    else:
        db.execute(
            "DELETE FROM menu_items WHERE id = ?",
            (item_id,)
        )

        flash("Menu item deleted successfully!")

    db.commit()

    return redirect(url_for("admin"))

@app.route("/orders/<int:order_id>/status", methods=["POST"])
@staff_required
def update_status(order_id):
    db = get_db()

    order = db.execute(
        "SELECT * FROM orders WHERE id = ?",
        (order_id,)
    ).fetchone()

    if order is None:
        abort(404)

    current_status = order["status"]
    requested_status = request.form.get("status")
    expected_status = NEXT_STATUS.get(current_status)

    # Reject invalid status changes
    if expected_status is None or requested_status != expected_status:
        flash("Invalid status change. Please refresh and try again.")
        return redirect(url_for("kitchen"))

    # Update only if the current status has not changed
    cursor = db.execute(
        """UPDATE orders SET status = ?
           WHERE id = ? AND status = ?""",
        (requested_status, order_id, current_status)
    )

    db.commit()

    if cursor.rowcount == 0:
        flash("Order status has already changed.")
    else:
        flash("Order status updated successfully!")

    return redirect(url_for("kitchen"))
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = get_db().execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        if user and check_password_hash(
            user["password_hash"], password
        ):
            session.clear()
            session["user_id"] = user["id"]
            session["role"] = user["role"]

            if user["role"] == "staff":
                return redirect(url_for("kitchen"))

            return redirect(url_for("menu"))

        flash("Invalid username or password.")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
from flask import session
from functools import wraps
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
