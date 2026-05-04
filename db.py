"""
price-tracker / db.py
SQLite database: products table + price history.
"""
import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "prices.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            url         TEXT NOT NULL UNIQUE,
            selector    TEXT NOT NULL,
            target_price REAL,
            active      INTEGER DEFAULT 1,
            created_at  TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS price_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id  INTEGER NOT NULL,
            price       REAL,
            currency    TEXT DEFAULT 'EUR',
            checked_at  TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
        """)
    print(f"Database ready: {DB_PATH}")


def add_product(name: str, url: str, selector: str, target_price: float = None) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT OR IGNORE INTO products (name, url, selector, target_price) VALUES (?,?,?,?)",
            (name, url, selector, target_price)
        )
        return cur.lastrowid


def get_products(active_only: bool = True) -> list:
    with get_conn() as conn:
        q = "SELECT * FROM products"
        if active_only:
            q += " WHERE active = 1"
        return [dict(r) for r in conn.execute(q).fetchall()]


def save_price(product_id: int, price: float, currency: str = "EUR"):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO price_history (product_id, price, currency) VALUES (?,?,?)",
            (product_id, price, currency)
        )


def get_history(product_id: int, limit: int = 30) -> list:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT price, currency, checked_at FROM price_history "
            "WHERE product_id = ? ORDER BY checked_at DESC LIMIT ?",
            (product_id, limit)
        ).fetchall()
        return [dict(r) for r in rows]


def get_last_price(product_id: int) -> float | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT price FROM price_history WHERE product_id = ? "
            "ORDER BY checked_at DESC LIMIT 1",
            (product_id,)
        ).fetchone()
        return row["price"] if row else None


if __name__ == "__main__":
    init_db()
    print("Database initialised.")
