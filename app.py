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
    return render_template("menu.html", items=SAMPLE_ITEMS)


# Individual item detail
@app.route("/menu/<int:item_id>")
def item_detail(item_id):
    for item in SAMPLE_ITEMS:
        if item["id"] == item_id:
            return render_template("item.html", item=item)

    abort(404)


# Place an order
@app.route("/order/new")
def new_order():
    return render_template("order.html", items=SAMPLE_ITEMS)


# Kitchen board
@app.route("/kitchen")
def kitchen():
    return render_template("kitchen.html", orders=SAMPLE_ORDERS)


# Order history
@app.route("/orders")
def orders():
    return render_template("history.html", orders=SAMPLE_ORDERS)


# Menu administration
@app.route("/admin")
def admin():
    return render_template("admin.html", items=SAMPLE_ITEMS)


# Custom 404 error page
@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
