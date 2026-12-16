# Shop-G

Django web application for managing a shop's stock and sales: items (*pieces*) and categories, stock movements, inventory, bills with PDF export, user accounts, notifications and activity history.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.1-092E20?logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![ReportLab](https://img.shields.io/badge/PDF-ReportLab-red)
![WhiteNoise](https://img.shields.io/badge/Static-WhiteNoise-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

## Features

- **Stock** — create, update and delete items with quantity, description and thumbnail; add or remove stock; organise items by category.
- **Inventory** view and stock data endpoint.
- **Billing** — create bills with line items, record payments, delete bills, export bills and orders as PDF (ReportLab).
- **Users** — login, logout, profile, password change and reset, user management.
- **Notifications and history** — activity history, notifications (mark one or all as read), reports.

## Architecture

| App | Models | Responsibility |
|---|---|---|
| `main/` | — | Settings, root URLs, home and error pages |
| `Stock/` | `Piece`, `Category` | Items, categories, stock movements, inventory |
| `Manager/` | `Bill`, `BillRow` | Bills, payments, PDF export |
| `User/` | `User`, `Notification` | Accounts, notifications, history, reports |

## Main routes

| Route | Description |
|---|---|
| `/` | Home |
| `/stock/`, `/stock/pieces/<id>/`, `/stock/pieces/create/` | Items |
| `/stock/pieces/add_stock/<id>/`, `/stock/pieces/remove_stock/<id>/` | Stock movements |
| `/stock/categories/`, `/stock/categories/create/` | Categories |
| `/stock/inventaire/`, `/stock/data/` | Inventory and stock data |
| `/manager/bills/`, `/manager/bill/create/`, `/manager/bill/<id>/` | Bills |
| `/manager/bill/<id>/payment/` | Record a payment |
| `/manager/bill/<id>/pdf/`, `/manager/order/<id>/pdf/` | PDF export |
| `/user/login/`, `/user/logout/`, `/user/profile/<id>/`, `/user/users/` | Accounts |
| `/user/history/`, `/user/report/`, `/user/notification/<id>/` | History, reports, notifications |
| `/admin/` | Django admin |

## Getting started

```bash
git clone https://github.com/Code-Growth-Alive/Shop-G.git
cd Shop-G
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
export DJANGO_SECRET_KEY="change-me"    # see .env.example
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

| Variable | Default | Purpose |
|---|---|---|
| `DJANGO_SECRET_KEY` | insecure dev key | Secret key — set it outside local development |
| `DJANGO_DEBUG` | `True` | Set to `False` in production |
| `EMAIL_HOST_PASSWORD` | — | SMTP password for the shop's email account |

## License

[MIT](LICENSE) © Code Growth Alive
