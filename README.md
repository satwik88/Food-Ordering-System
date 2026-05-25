# Food Ordering System

A **CLI-based** food ordering application in **Python** with full **MySQL** persistence. Built with **OOP** layering: models, repositories, services, and a command-line interface.

## Features

- User registration and login (password hashing)
- Browse full menu or filter by category
- Shopping cart — add, view, remove items
- Place orders (persisted with relational integrity)
- **Order status lifecycle**: Pending → Confirmed → Completed (or Cancelled)
- Track order status, cancel orders, filter history by status
- Kitchen menu for staff to advance order status

## Tech Stack

| Layer        | Technology              |
|-------------|-------------------------|
| Language    | Python 3.10+            |
| Database    | MySQL 8+                |
| Connector   | mysql-connector-python  |
| Interface   | CLI (stdin/stdout)      |

## Database Schema

```
users ──────< orders ──────< order_items >────── menu_items
```

| Table         | Purpose                                      |
|---------------|----------------------------------------------|
| `users`       | Accounts (username, email, password hash)    |
| `menu_items`  | Food catalog with price and category         |
| `orders`      | Orders linked to users                       |
| `order_items` | Line items (qty, unit price snapshot)        |

Foreign keys enforce referential integrity between all related tables.

## Project Structure

```
Food Ordering System/
├── main.py                 # Entry point
├── config.py               # Environment-based DB config
├── schema.sql              # MySQL DDL + seed menu
├── database/
│   └── connection.py       # Connection & transaction manager
├── models/                 # Domain entities (dataclasses)
├── repositories/           # Data access (SQL)
├── services/               # Business logic
└── cli/
    └── app.py              # Interactive menus
```

## Setup

### 1. Prerequisites

- Python 3.10+
- MySQL Server 8+

### 2. Install dependencies

```bash
cd "Food Ordering System"
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

### 3. Configure database

Copy `.env.example` to `.env` and set your MySQL credentials:

```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=food_ordering_db
```

### 4. Create schema

```bash
mysql -u root -p < schema.sql
```

This creates `food_ordering_db`, all tables, indexes, foreign keys, and sample menu items.

### 5. Run the app

```bash
python main.py
```

## Usage Flow

1. **Register** or **Login**
2. **Browse menu** — note item IDs
3. **Add to cart** — enter ID and quantity
4. **Place order** — confirm checkout
5. **Order history** — review past orders (filter by status)
6. **Track order status** — check current status and next steps
7. **Cancel order** — cancel pending or confirmed orders
8. **Kitchen** (staff) — confirm, complete, or cancel any order by ID

### Status workflow

```
pending ──► confirmed ──► completed
   │            │
   └────────────┴──► cancelled
```

| Status    | Meaning                          |
|-----------|----------------------------------|
| Pending   | Just placed, awaiting kitchen    |
| Confirmed | Kitchen accepted the order       |
| Completed | Order fulfilled                  |
| Cancelled | Order cancelled                  |

## Architecture (OOP)

- **Models** — `User`, `MenuItem`, `Order`, `OrderItem` dataclasses
- **Repositories** — encapsulate SQL; no business rules
- **Services** — auth, menu, cart/order logic
- **CLI** — presentation only; delegates to services

Orders and order items are inserted in a **single transaction** so totals and line items stay consistent.

## License

MIT — use freely for learning and projects.
