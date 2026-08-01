import sqlite3

DATABASE = "users.db"


def connect():
    return sqlite3.connect(DATABASE)


def create_tables():
    conn = connect()
    cursor = conn.cursor()

    # Users
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    # History
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        tool TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Favorites
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS favorites (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        tool TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


# ---------------- USERS ----------------

def add_user(username, email, password):
    conn = connect()
    conn.execute(
        "INSERT INTO users(username,email,password) VALUES(?,?,?)",
        (username, email, password)
    )
    conn.commit()
    conn.close()


def get_user(email, password):
    conn = connect()
    user = conn.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email, password)
    ).fetchone()
    conn.close()
    return user


# ---------------- HISTORY ----------------

def save_history(username, tool, content):
    conn = connect()
    conn.execute(
        "INSERT INTO history(username,tool,content) VALUES(?,?,?)",
        (username, tool, content)
    )
    conn.commit()
    conn.close()


def get_history(username):
    conn = connect()
    rows = conn.execute(
        "SELECT * FROM history WHERE username=? ORDER BY id DESC",
        (username,)
    ).fetchall()
    conn.close()
    return rows


# ---------------- FAVORITES ----------------

def save_favorite(username, tool, content):
    conn = connect()
    conn.execute(
        "INSERT INTO favorites(username,tool,content) VALUES(?,?,?)",
        (username, tool, content)
    )
    conn.commit()
    conn.close()


def get_favorites(username):
    conn = connect()
    rows = conn.execute(
        "SELECT * FROM favorites WHERE username=? ORDER BY id DESC",
        (username,)
    ).fetchall()
    conn.close()
    return rows


def delete_favorite(favorite_id):
    conn = connect()
    conn.execute(
        "DELETE FROM favorites WHERE id=?",
        (favorite_id,)
    )
    conn.commit()
    conn.close()


create_tables()