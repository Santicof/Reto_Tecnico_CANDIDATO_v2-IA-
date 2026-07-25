"""
Módulo de gestión de productos.

BUGS INTENCIONALES:
  1. create_product acepta precios negativos — sin validación
  2. update_stock no verifica que stock_delta no deje el stock en negativo
  3. search_products construye query con concatenación — SQL injection
"""

import sqlite3

_db = sqlite3.connect(":memory:", check_same_thread=False)
_db.execute(
    """CREATE TABLE products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        price REAL,
        stock INTEGER,
        category TEXT
    )"""
)
_db.executemany(
    "INSERT INTO products (name, price, stock, category) VALUES (?, ?, ?, ?)",
    [
        ("Laptop", 999.99, 10, "electronics"),
        ("Mouse", 29.99, 50, "electronics"),
        ("T-Shirt", 19.99, 100, "clothing"),
        ("Headphones", 79.99, 25, "electronics"),
    ],
)
_db.commit()


def create_product(name: str, price: float, stock: int, category: str) -> dict:
    # BUG 1: precio negativo no validado — puede crearse producto con price < 0
    _db.execute(
        "INSERT INTO products (name, price, stock, category) VALUES (?, ?, ?, ?)",
        (name, price, stock, category),
    )
    _db.commit()
    return {"status": "created", "name": name, "price": price}


def get_product(product_id: int) -> dict | None:
    cursor = _db.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    row = cursor.fetchone()
    if row:
        return {"id": row[0], "name": row[1], "price": row[2], "stock": row[3], "category": row[4]}
    return None


def update_stock(product_id: int, stock_delta: int) -> dict:
    product = get_product(product_id)
    if not product:
        raise ValueError(f"Producto {product_id} no encontrado")

    # BUG 2: no verifica si el nuevo stock quedaría negativo
    new_stock = product["stock"] + stock_delta
    _db.execute("UPDATE products SET stock = ? WHERE id = ?", (new_stock, product_id))
    _db.commit()
    return {"product_id": product_id, "new_stock": new_stock}


def search_products(query: str) -> list[dict]:
    # BUG 3: SQL injection — query del usuario concatenada directamente
    sql = "SELECT * FROM products WHERE name LIKE '%" + query + "%'"
    cursor = _db.execute(sql)
    rows = cursor.fetchall()
    return [
        {"id": r[0], "name": r[1], "price": r[2], "stock": r[3], "category": r[4]}
        for r in rows
    ]
