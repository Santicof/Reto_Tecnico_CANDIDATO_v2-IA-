"""
Módulo de autenticación de usuarios.

BUGS INTENCIONALES:
  1. SECRET_KEY hardcodeado en el código fuente
  2. Contraseñas almacenadas en texto plano — sin hashing
  3. Sin límite de intentos de login — vulnerable a fuerza bruta
  4. Construcción de query con f-string — SQL injection
"""

import sqlite3

# BUG 1: secret hardcodeado en el código — debe venir de variable de entorno
SECRET_KEY = "super_secret_key_1234"

# Base de datos en memoria para el ejemplo
_db = sqlite3.connect(":memory:", check_same_thread=False)
_db.execute(
    "CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)"
)
_db.execute("INSERT INTO users VALUES (1, 'admin', 'admin123', 'admin')")
_db.execute("INSERT INTO users VALUES (2, 'user1', 'pass123', 'customer')")
_db.commit()


def register_user(username: str, password: str, role: str = "customer") -> dict:
    # BUG 2: contraseña guardada en texto plano — debe hashearse con bcrypt o similar
    _db.execute(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        (username, password, role),
    )
    _db.commit()
    return {"status": "created", "username": username}


def login(username: str, password: str) -> dict | None:
    # BUG 3: sin límite de intentos — permite fuerza bruta ilimitada
    # BUG 4: SQL injection — el username se interpola directamente en la query
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    cursor = _db.execute(query)
    user = cursor.fetchone()

    if user:
        return {"user_id": user[0], "username": user[1], "role": user[3]}
    return None


def get_user_by_id(user_id: int) -> dict | None:
    cursor = _db.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    if user:
        return {"user_id": user[0], "username": user[1], "role": user[3]}
    return None
