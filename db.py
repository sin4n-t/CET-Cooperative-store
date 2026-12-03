"""
db.py - the ONLY file that talks to MySQL (database: cet_coop).

The pygame UI imports this module and never writes SQL itself, so merging with the
team project later is just `import db`.

Setup:  pip install mysql-connector-python
        run schema.sql once, then set your MySQL password below
        (or set the environment variable CET_DB_PASSWORD).
Check:  python db.py      -> prints how many items each category has
"""
import os
import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": os.environ.get("CET_DB_HOST", "localhost"),
    "user": os.environ.get("CET_DB_USER", "root"),
    "password": os.environ.get("CET_DB_PASSWORD", "1234"),   # <-- edit this
    "database": "users",
}


class DBError(Exception):
    """Anything that goes wrong talking to the database (message is safe to show the user)."""


class OutOfStock(DBError):
    """Checkout failed because stock changed. .problems is a list of readable lines."""
    def __init__(self, problems):
        super().__init__("Some items are unavailable")
        self.problems = problems


def _connect():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Error as err:
        raise DBError("Could not connect to MySQL. Is the server running, and is the "
                      "password in db.py correct?\n(" + str(err) + ")") from err


def _query(sql, params=()):
    conn = _connect()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        return cur.fetchall()
    except Error as err:
        raise DBError("Database error: " + str(err)) from err
    finally:
        conn.close()


_COLUMNS = "item_id AS id, name, note, price, quantity AS qty"


def get_items(category):
    """Rows for one category page: [{'id','name','note','price','qty'}, ...]. Call when a page opens."""
    return _query(f"SELECT {_COLUMNS} FROM stock WHERE category = %s ORDER BY item_id", (category,))


def get_items_by_ids(ids):
    """Same shape as get_items, for specific items (used by the cart page to see live stock/prices)."""
    ids = list(ids)
    if not ids:
        return []
    marks = ",".join(["%s"] * len(ids))
    return _query(f"SELECT {_COLUMNS} FROM stock WHERE item_id IN ({marks})", ids)


def place_order(cart, customer=None):
    """
    Turn {item_id: qty} into an order. Returns the new order_id.

    Everything happens in ONE transaction:
      lock the stock rows -> re-check availability -> insert order + items -> reduce stock -> commit.
    If anything fails, nothing is saved (stock never ends up half-updated).
    Raises OutOfStock if stock changed since the item was added, DBError for anything else.
    """
    if not cart:
        raise DBError("Your cart is empty.")
    ids = sorted(cart)                      # fixed lock order avoids deadlocks between two buyers
    marks = ",".join(["%s"] * len(ids))

    conn = _connect()
    try:
        conn.start_transaction()
        cur = conn.cursor(dictionary=True)
        cur.execute(f"SELECT item_id, name, price, quantity FROM stock "
                    f"WHERE item_id IN ({marks}) ORDER BY item_id FOR UPDATE", ids)
        rows = {r["item_id"]: r for r in cur.fetchall()}

        problems = []
        for iid in ids:
            want, row = cart[iid], rows.get(iid)
            if row is None:
                problems.append(f"Item #{iid} no longer exists")
            elif row["quantity"] <= 0:
                problems.append(f"{row['name']}: out of stock")
            elif row["quantity"] < want:
                problems.append(f"{row['name']}: only {row['quantity']} left (you wanted {want})")
        if problems:
            conn.rollback()
            raise OutOfStock(problems)

        total = sum(rows[i]["price"] * cart[i] for i in ids)
        cur.execute("INSERT INTO orders (customer, total) VALUES (%s, %s)", (customer, total))
        order_id = cur.lastrowid
        for iid in ids:
            cur.execute("INSERT INTO order_items (order_id, item_id, qty, price) VALUES (%s, %s, %s, %s)",
                        (order_id, iid, cart[iid], rows[iid]["price"]))
            cur.execute("UPDATE stock SET quantity = quantity - %s WHERE item_id = %s", (cart[iid], iid))
        conn.commit()
        return order_id
    except Error as err:
        try:
            conn.rollback()
        except Error:
            pass
        raise DBError("Could not place the order: " + str(err)) from err
    finally:
        conn.close()


if __name__ == "__main__":          # quick connection test:  python db.py
    for cat in ("Books", "Stationery", "Calculators", "Notebooks", "Miscellaneous"):
        print(f"{cat:14} {len(get_items(cat))} items")
