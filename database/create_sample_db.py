# database/create_sample_db.py

"""
Creates a local SQLite sample database.

WHY THIS FILE IS USED:
- We do not have AWS credentials or an existing DB.
- So we create our own local SQLite DB.
- This DB is used to test Text-to-SQL locally.
"""

import sqlite3
import random
from datetime import datetime, timedelta

from app.config import DB_PATH


# Fixed seed gives repeatable sample data every time
random.seed(42)

# Make sure data/ folder exists
DB_PATH.parent.mkdir(exist_ok=True)

# Connect to SQLite database
conn = sqlite3.connect(DB_PATH)

# Enable foreign key support in SQLite
conn.execute("PRAGMA foreign_keys = ON")

cursor = conn.cursor()

# Drop child tables first because they depend on parent tables
cursor.execute("DROP TABLE IF EXISTS order_items")
cursor.execute("DROP TABLE IF EXISTS orders")
cursor.execute("DROP TABLE IF EXISTS products")
cursor.execute("DROP TABLE IF EXISTS customers")

# Customers table stores buyer information
cursor.execute("""
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT NOT NULL,
    email TEXT,
    city TEXT
)
""")

# Products table stores product catalog information
cursor.execute("""
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT NOT NULL,
    category TEXT,
    price REAL
)
""")

# Orders table stores each order placed by customers
cursor.execute("""
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    order_date TEXT,
    status TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
)
""")

# Order items table stores products inside each order
cursor.execute("""
CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER,
    unit_price REAL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
)
""")

cities = ["Chennai", "Bangalore", "Mumbai", "Delhi", "Hyderabad"]
categories = ["Electronics", "Furniture", "Clothing", "Sports", "Books"]
statuses = ["completed", "pending", "cancelled"]

# Insert 100 customers
customers = [
    (
        f"Customer_{i}",
        f"user{i}@mail.com",
        random.choice(cities)
    )
    for i in range(1, 101)
]

cursor.executemany("""
INSERT INTO customers (customer_name, email, city)
VALUES (?, ?, ?)
""", customers)

# Insert 50 products
products = [
    (
        f"Product_{i}",
        random.choice(categories),
        random.randint(500, 50000)
    )
    for i in range(1, 51)
]

cursor.executemany("""
INSERT INTO products (product_name, category, price)
VALUES (?, ?, ?)
""", products)

# Insert 500 orders
orders = []
for _ in range(500):
    order_date = datetime.now() - timedelta(days=random.randint(0, 365))

    orders.append((
        random.randint(1, 100),
        order_date.strftime("%Y-%m-%d"),
        random.choice(statuses)
    ))

cursor.executemany("""
INSERT INTO orders (customer_id, order_date, status)
VALUES (?, ?, ?)
""", orders)

# Insert 1000 order items
order_items = []

for _ in range(1000):
    order_id = random.randint(1, 500)
    product_id = random.randint(1, 50)
    quantity = random.randint(1, 5)

    cursor.execute(
        "SELECT price FROM products WHERE product_id = ?",
        (product_id,)
    )

    unit_price = cursor.fetchone()[0]

    order_items.append((
        order_id,
        product_id,
        quantity,
        unit_price
    ))

cursor.executemany("""
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
VALUES (?, ?, ?, ?)
""", order_items)

conn.commit()
conn.close()

print(f"Sample database created successfully at: {DB_PATH}")