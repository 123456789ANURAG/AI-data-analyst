"""
setup_db.py
Creates a SQLite database with sample business tables for the RAG analyst to query.
Run this once before starting the app.
"""

import sqlite3
import pandas as pd
import numpy as np
import random
import os
from datetime import datetime, timedelta

random.seed(0)
np.random.seed(0)

DB_PATH = os.path.join(os.path.dirname(__file__), "../data/business.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

REGIONS    = ["North", "South", "East", "West"]
CATEGORIES = ["Electronics", "Apparel", "Home & Kitchen", "Books", "Sports"]
SEGMENTS   = ["Consumer", "Corporate", "SMB"]

conn = sqlite3.connect(DB_PATH)

# ── customers ──────────────────────────────────────────────────────────────────
customers = pd.DataFrame({
    "customer_id":   [f"C{i:04d}" for i in range(1, 301)],
    "name":          [f"Customer {i}" for i in range(1, 301)],
    "region":        [random.choice(REGIONS) for _ in range(300)],
    "segment":       [random.choice(SEGMENTS) for _ in range(300)],
    "signup_date":   [(datetime(2022,1,1) + timedelta(days=random.randint(0,900))).date()
                      for _ in range(300)],
})
customers.to_sql("customers", conn, if_exists="replace", index=False)

# ── products ───────────────────────────────────────────────────────────────────
products = pd.DataFrame({
    "product_id":   [f"P{i:03d}" for i in range(1, 51)],
    "name":         [f"Product {i}" for i in range(1, 51)],
    "category":     [random.choice(CATEGORIES) for _ in range(50)],
    "unit_price":   [round(random.uniform(10, 500), 2) for _ in range(50)],
    "stock":        [random.randint(0, 200) for _ in range(50)],
})
products.to_sql("products", conn, if_exists="replace", index=False)

# ── sales ──────────────────────────────────────────────────────────────────────
sales_rows = []
for i in range(1, 2001):
    cust = customers.sample(1).iloc[0]
    prod = products.sample(1).iloc[0]
    qty  = random.randint(1, 8)
    disc = random.choice([0, 0, 0, 0.1, 0.2])
    rev  = round(prod["unit_price"] * qty * (1 - disc), 2)
    date = datetime(2023,1,1) + timedelta(days=random.randint(0, 730))
    sales_rows.append({
        "sale_id":     f"S{i:05d}",
        "customer_id": cust["customer_id"],
        "product_id":  prod["product_id"],
        "region":      cust["region"],
        "sale_date":   date.date(),
        "quantity":    qty,
        "discount":    disc,
        "revenue":     rev,
        "profit":      round(rev * random.uniform(0.1, 0.45), 2),
    })
sales = pd.DataFrame(sales_rows)
sales.to_sql("sales", conn, if_exists="replace", index=False)

# ── employees ──────────────────────────────────────────────────────────────────
departments = ["Sales", "Marketing", "Engineering", "HR", "Finance"]
employees = pd.DataFrame({
    "emp_id":     [f"E{i:03d}" for i in range(1, 51)],
    "name":       [f"Employee {i}" for i in range(1, 51)],
    "department": [random.choice(departments) for _ in range(50)],
    "salary":     [random.randint(35000, 120000) for _ in range(50)],
    "hire_date":  [(datetime(2018,1,1) + timedelta(days=random.randint(0,1800))).date()
                   for _ in range(50)],
    "region":     [random.choice(REGIONS) for _ in range(50)],
})
employees.to_sql("employees", conn, if_exists="replace", index=False)

conn.close()
print(f"✅  Database created at {DB_PATH}")
print("    Tables: customers, products, sales, employees")
