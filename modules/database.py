import sqlite3
import hashlib
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "nautica.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_connection()
    c = conn.cursor()

    c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            code TEXT UNIQUE NOT NULL,
            role TEXT NOT NULL DEFAULT 'colaborador',
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            name TEXT NOT NULL,
            identifier TEXT UNIQUE NOT NULL,
            status TEXT NOT NULL DEFAULT 'disponivel',
            notes TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            duration_label TEXT NOT NULL,
            duration_minutes INTEGER NOT NULL,
            price REAL NOT NULL,
            updated_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS rentals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            client_name TEXT,
            quantity INTEGER DEFAULT 1,
            start_time TEXT NOT NULL,
            expected_return TEXT NOT NULL,
            actual_return TEXT,
            price_id INTEGER,
            total_value REAL,
            fine REAL DEFAULT 0,
            fine_applied INTEGER DEFAULT 0,
            status TEXT DEFAULT 'ativo',
            notes TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(item_id) REFERENCES inventory(id),
            FOREIGN KEY(price_id) REFERENCES prices(id)
        );

        CREATE TABLE IF NOT EXISTS fines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rental_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            reason TEXT,
            applied INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(rental_id) REFERENCES rentals(id)
        );
    """)

    # Default staff user
    c.execute("SELECT COUNT(*) FROM users WHERE role='staff'")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO users (name, code, role) VALUES (?, ?, ?)",
                  ("Patrão", "1234", "staff"))

    # Default colaborador
    c.execute("SELECT COUNT(*) FROM users WHERE role='colaborador'")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO users (name, code, role) VALUES (?, ?, ?)",
                  ("Colaborador Demo", "0001", "colaborador"))

    # Default prices
    c.execute("SELECT COUNT(*) FROM prices")
    if c.fetchone()[0] == 0:
        defaults = [
            ("kayak", "30 min", 30, 5.0),
            ("kayak", "1 hora", 60, 8.0),
            ("kayak", "2 horas", 120, 14.0),
            ("gaivota", "30 min", 30, 6.0),
            ("gaivota", "1 hora", 60, 10.0),
            ("gaivota", "2 horas", 120, 18.0),
            ("sup", "30 min", 30, 7.0),
            ("sup", "1 hora", 60, 12.0),
            ("sup", "2 horas", 120, 20.0),
        ]
        c.executemany("INSERT INTO prices (category, duration_label, duration_minutes, price) VALUES (?,?,?,?)", defaults)

    # Demo inventory
    c.execute("SELECT COUNT(*) FROM inventory")
    if c.fetchone()[0] == 0:
        demo = [
            ("kayak", "Kayak Simples 1", "KS-001"),
            ("kayak", "Kayak Simples 2", "KS-002"),
            ("kayak", "Kayak Duplo 1", "KD-001"),
            ("gaivota", "Gaivota 1", "GV-001"),
            ("gaivota", "Gaivota 2", "GV-002"),
            ("sup", "Prancha SUP 1", "SUP-001"),
            ("sup", "Prancha SUP 2", "SUP-002"),
        ]
        c.executemany("INSERT INTO inventory (category, name, identifier) VALUES (?,?,?)", demo)

    conn.commit()
    conn.close()

# --- AUTH ---
def authenticate(code):
    conn = get_connection()
    user = conn.execute("SELECT * FROM users WHERE code=?", (code,)).fetchone()
    conn.close()
    return dict(user) if user else None

# --- USERS ---
def get_all_users(conn=None):
    close = conn is None
    if close: conn = get_connection()
    rows = conn.execute("SELECT * FROM users ORDER BY role, name").fetchall()
    if close: conn.close()
    return [dict(r) for r in rows]

def add_user(name, code, role):
    conn = get_connection()
    try:
        conn.execute("INSERT INTO users (name, code, role) VALUES (?,?,?)", (name, code, role))
        conn.commit()
        return True, "Utilizador criado com sucesso."
    except sqlite3.IntegrityError:
        return False, "Código já existe."
    finally:
        conn.close()

def update_user(user_id, name, code, role):
    conn = get_connection()
    try:
        conn.execute("UPDATE users SET name=?, code=?, role=? WHERE id=?", (name, code, role, user_id))
        conn.commit()
        return True, "Utilizador atualizado."
    except sqlite3.IntegrityError:
        return False, "Código já em uso."
    finally:
        conn.close()

def delete_user(user_id):
    conn = get_connection()
    conn.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()

# --- INVENTORY ---
def get_inventory(category=None, status=None):
    conn = get_connection()
    q = "SELECT * FROM inventory WHERE 1=1"
    params = []
    if category:
        q += " AND category=?"; params.append(category)
    if status:
        q += " AND status=?"; params.append(status)
    q += " ORDER BY category, name"
    rows = conn.execute(q, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_inventory_item(category, name, identifier, notes=""):
    conn = get_connection()
    try:
        conn.execute("INSERT INTO inventory (category, name, identifier, notes) VALUES (?,?,?,?)",
                     (category, name, identifier, notes))
        conn.commit()
        return True, "Item adicionado."
    except sqlite3.IntegrityError:
        return False, "Identificador já existe."
    finally:
        conn.close()

def update_inventory_item(item_id, category, name, identifier, status, notes):
    conn = get_connection()
    try:
        conn.execute("UPDATE inventory SET category=?,name=?,identifier=?,status=?,notes=? WHERE id=?",
                     (category, name, identifier, status, notes, item_id))
        conn.commit()
        return True, "Item atualizado."
    except sqlite3.IntegrityError:
        return False, "Identificador já em uso."
    finally:
        conn.close()

def delete_inventory_item(item_id):
    conn = get_connection()
    conn.execute("DELETE FROM inventory WHERE id=?", (item_id,))
    conn.commit()
    conn.close()

def set_item_status(item_id, status):
    conn = get_connection()
    conn.execute("UPDATE inventory SET status=? WHERE id=?", (status, item_id))
    conn.commit()
    conn.close()

# --- PRICES ---
def get_prices(category=None):
    conn = get_connection()
    q = "SELECT * FROM prices"
    params = []
    if category:
        q += " WHERE category=?"; params.append(category)
    q += " ORDER BY category, duration_minutes"
    rows = conn.execute(q, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_price(category, duration_label, duration_minutes, price):
    conn = get_connection()
    conn.execute("INSERT INTO prices (category, duration_label, duration_minutes, price) VALUES (?,?,?,?)",
                 (category, duration_label, duration_minutes, price))
    conn.commit()
    conn.close()

def update_price(price_id, category, duration_label, duration_minutes, price):
    conn = get_connection()
    conn.execute("UPDATE prices SET category=?,duration_label=?,duration_minutes=?,price=?,updated_at=datetime('now') WHERE id=?",
                 (category, duration_label, duration_minutes, price, price_id))
    conn.commit()
    conn.close()

def delete_price(price_id):
    conn = get_connection()
    conn.execute("DELETE FROM prices WHERE id=?", (price_id,))
    conn.commit()
    conn.close()

# --- RENTALS ---
def create_rental(user_id, item_id, client_name, start_time, expected_return, price_id, total_value, quantity=1, notes=""):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""INSERT INTO rentals
        (user_id, item_id, client_name, quantity, start_time, expected_return, price_id, total_value, status, notes)
        VALUES (?,?,?,?,?,?,?,?,'ativo',?)""",
        (user_id, item_id, client_name, quantity, start_time, expected_return, price_id, total_value, notes))
    rental_id = c.lastrowid
    conn.execute("UPDATE inventory SET status='alugado' WHERE id=?", (item_id,))
    conn.commit()
    conn.close()
    return rental_id

def get_active_rentals():
    conn = get_connection()
    rows = conn.execute("""
        SELECT r.*, u.name as user_name, i.name as item_name, i.category, i.identifier,
               p.duration_label, p.price as unit_price
        FROM rentals r
        JOIN users u ON r.user_id=u.id
        JOIN inventory i ON r.item_id=i.id
        LEFT JOIN prices p ON r.price_id=p.id
        WHERE r.status='ativo'
        ORDER BY r.expected_return
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def close_rental(rental_id, actual_return, fine=0, fine_applied=0):
    conn = get_connection()
    rental = conn.execute("SELECT * FROM rentals WHERE id=?", (rental_id,)).fetchone()
    conn.execute("""UPDATE rentals SET actual_return=?,fine=?,fine_applied=?,status='concluido' WHERE id=?""",
                 (actual_return, fine, fine_applied, rental_id))
    conn.execute("UPDATE inventory SET status='disponivel' WHERE id=?", (rental['item_id'],))
    conn.commit()
    conn.close()

def get_rentals_by_date_range(start_date, end_date):
    conn = get_connection()
    rows = conn.execute("""
        SELECT r.*, u.name as user_name, i.name as item_name, i.category, i.identifier,
               p.duration_label
        FROM rentals r
        JOIN users u ON r.user_id=u.id
        JOIN inventory i ON r.item_id=i.id
        LEFT JOIN prices p ON r.price_id=p.id
        WHERE date(r.created_at) BETWEEN ? AND ?
        ORDER BY r.created_at DESC
    """, (start_date, end_date)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_summary_by_category(start_date, end_date):
    conn = get_connection()
    rows = conn.execute("""
        SELECT i.category, COUNT(*) as total_rentals,
               SUM(r.total_value) as total_value,
               SUM(r.fine) as total_fines
        FROM rentals r
        JOIN inventory i ON r.item_id=i.id
        WHERE date(r.created_at) BETWEEN ? AND ?
        GROUP BY i.category
    """, (start_date, end_date)).fetchall()
    conn.close()
    return [dict(r) for r in rows]
