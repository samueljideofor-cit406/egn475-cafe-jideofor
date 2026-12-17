# Café Calle Ocho

A Flask web application that allows customers to order Cuban food and drinks and café staff to manage orders and menu items.

## Live Website

https://samueljideofor34.pythonanywhere.com

## Project Option and Target Users

Option A: Café Order Board.

The application is designed for café customers, kitchen staff, and café managers.

## Features

- Browse menu items and prices.
- View individual menu items.
- Place customer orders.
- View order history.
- Log in using customer and staff accounts.
- Manage orders through the kitchen board.
- Update order statuses.
- Add, edit, and delete menu items.
- Store information using SQLite.
- Password hashing and role-based route protection.

## Screenshots

### Menu Page
![Menu](screenshots/menu.webp)

### Place an Order
![Place Order](screenshots/place-order.webp)

### Kitchen Board
![Kitchen Board](screenshots/kitchen-board.webp)

### Menu Administration
![Menu Administration](screenshots/menu-admin.webp)

## How to Run Locally

Clone the repository:

```bash
git clone https://github.com/samueljideofor-cit406/egn475-cafe-jideofor.git
cd egn475-cafe-jideofor
```

Create and activate a virtual environment on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the required packages:

```bash
pip install -r requirements.txt
```

Initialize the database:

```bash
flask --app app init-db
```

Run the application:

```bash
flask --app app run
```

Open http://127.0.0.1:5000 in your browser.

## Demo Accounts

These are classroom test accounts on the live website.

| Role | Username | Password |
|---|---|---|
| Customer | demo_customer | CafeDemo123! |
| Staff | demo_staff | StaffDemo123! |

## Technologies Used

- Python 3.12
- Flask
- SQLite
- HTML
- Pico CSS
- Git and GitHub
- pytest
- PythonAnywhere

## Artificial Intelligence and Copilot

I used GitHub Copilot to assist with code suggestions
and code review. I also used ChatGPT to help troubleshoot
errors, prepare the app for deployment, and configure
PythonAnywhere.

I reviewed the suggestions and tested the application
to make sure its features worked correctly.

## Testing

All 20 automated pytest tests passed before deployment.
Customer and staff accounts were successfully tested
on the live website.

An outside user successfully placed an order on their
phone and reported no difficulties.

## Known Limitations and Next Steps

- Improve the mobile layout of the order history table.
- Add customer self-registration.
- Hide staff navigation links from customer accounts.
- Add online payment functionality.
- Renew the free PythonAnywhere hosting monthly.

## Developer

Samuel O. Jideofor

Atlantis University

EGN475 - Software Engineering Project