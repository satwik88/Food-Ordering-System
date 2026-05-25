# 🍽️ Food Ordering System

A **CLI-based food ordering application** built in Python with full MySQL persistence. Demonstrates clean layered architecture — models, repositories, services, and a terminal interface — with real-world features like password hashing, cart management, transactional order placement, and a kitchen workflow.

---

## ✨ Features

**Customer side**
- Register and login with hashed passwords
- Browse full menu or filter by category
- Cart management — add, view, remove items
- Place orders persisted with full relational integrity
- View order history, filter by status, cancel pending/confirmed orders
- Track the status and next expected step for any order

**Kitchen / Staff side**
- Confirm, complete, or cancel any order by ID
- Full status lifecycle enforcement

---

## 🛠️ Tech Stack

| Layer      | Technology               |
|------------|--------------------------|
| Language   | Python 3.10+             |
| Database   | MySQL 8+                 |
| Connector  | mysql-connector-python   |
| Config     | python-dotenv            |
| Interface  | CLI (stdin / stdout)     |

---

## 🗄️ Database Schema

```
users ──────< orders ──────< order_items >────── menu_items
```

| Table         | Purpose                                        |
|---------------|------------------------------------------------|
| `users`       | Accounts — username, email, bcrypt hash        |
| `menu_items`  | Food catalog with price, category, availability|
| `orders`      | Orders linked to users with status tracking    |
| `order_items` | Line items — quantity + unit price snapshot    |

All foreign keys are enforced at the database level. Orders and their line items are inserted in a **single transaction** to keep totals consistent.

---

## 📁 Project Structure

```
Food-Ordering-System/
├── main.py                  # Entry point
├── config.py                # .env-based DB config
├── schema.sql               # DDL + seed menu data
├── requirements.txt
├── .env.example
├── database/
│   └── connection.py        # Connection & transaction manager
├── models/                  # Domain dataclasses (User, MenuItem, Order, OrderItem)
├── repositories/            # Pure SQL — no business logic
├── services/                # Auth, menu, cart, order logic
└── cli/
    └── app.py               # Interactive menus, delegates to services
```

---

## 🚀 Setup

### Prerequisites
- Python 3.10+
- MySQL Server 8+

### 1. Clone the repo

```bash
git clone https://github.com/satwik88/Food-Ordering-System.git
cd Food-Ordering-System
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

Copy `.env.example` to `.env` and fill in your MySQL credentials:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=food_ordering_db
```

### 5. Create the database schema

```bash
mysql -u root -p < schema.sql
```

This creates `food_ordering_db`, all tables, indexes, foreign keys, and sample menu items.

### 6. Run the app

```bash
python main.py
```

---

## 🔄 Order Status Lifecycle

```
pending ──► confirmed ──► completed
   │             │
   └─────────────┴──► cancelled
```

| Status      | Meaning                          |
|-------------|----------------------------------|
| `pending`   | Just placed, awaiting kitchen    |
| `confirmed` | Kitchen accepted the order       |
| `completed` | Order fulfilled and delivered    |
| `cancelled` | Cancelled by customer or kitchen |

---

## 🏗️ Architecture (OOP Layers)

| Layer            | Responsibility                                     |
|------------------|----------------------------------------------------|
| **Models**       | Pure dataclasses — `User`, `MenuItem`, `Order`, `OrderItem` |
| **Repositories** | All SQL queries; no business rules leak here       |
| **Services**     | Auth, menu browsing, cart logic, order placement   |
| **CLI**          | Presentation only; calls services, never the DB    |

This separation means the database can be swapped out or the CLI replaced with a web frontend without touching business logic.

---

## 📄 License

MIT — free to use for learning and projects.
