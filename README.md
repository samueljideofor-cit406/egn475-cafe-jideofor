# Café Calle Ocho

**Option A — Café ordering application**

## Problem statement
Café Calle Ocho currently takes customer orders in person and communicates them verbally or through paper tickets. This can cause long waiting times, incorrect orders and confusion between customers and kitchen staff. Our prototype will provide a digital menu, an ordering system and an order tracking board so that customers can place orders easily and employees can manage orders more efficiently.

## Personas
- **Maria Rodriguez — Customer**: Goals: Order quickly, view prices and avoid long lines. Frustrations: Long waits, incorrect orders and not knowing when food is ready. Technology comfort: High; regularly uses websites and smartphone apps. Quote: “I want to order my food without having to wait in a long line.”
- **Carlos Martinez — Kitchen staff**: Goals: Prepare orders correctly and stay organized. Frustrations: Missing tickets, unclear instructions and confusion during busy hours. Technology comfort: Moderate; prefers simple applications. Quote: “I need a simple way to see which orders I need to prepare next.”

## Must-have features
- Digital food and drink menu
- Display item prices
- Place customer orders
- Kitchen order board
- Update status: received, preparing, ready and picked up
- View order history
- Add, edit and remove menu items

## Not in this prototype
- Online payments
- SMS notifications
- Native mobile application
- Customer loyalty rewards
- Delivery services
- Advanced sales reports

## Week 3 - Flask Application

### Project Description
Café Calle Ocho is a web application designed to help
a Cuban café manage its menu and customer orders.

### Features
- Home page
- Dynamic menu page
- Individual menu item details
- Customer order form
- Kitchen board
- Order history
- Menu administration
- Custom 404 error page

### Technologies Used
- Python
- Flask
- Jinja
- HTML
- Pico CSS
- GitHub
- VS Code

### How to Run
1. Activate the virtual environment.
2. Install dependencies: pip install -r requirements.txt
3. Run: python -m flask --app app run --debug
4. Open http://127.0.0.1:5000/

### Current Limitations
The application uses Python lists and dictionaries
as sample data. Orders and menu changes are not saved
because a database has not been connected yet.
