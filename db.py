import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "bot.db"

SERVICES = [
    ("Мужская стрижка", 80000, 45),
    ("Стрижка + борода", 120000, 60),
    ("Детская стрижка", 60000, 30),
    ("Окрашивание", 250000, 120),
    ("Укладка", 70000, 30),
]

PRODUCTS = [
    ("Уход", "Шампунь для волос 250 мл", 65000),
    ("Уход", "Бальзам для бороды 50 мл", 55000),
    ("Уход", "Масло для бороды 30 мл", 70000),
    ("Стайлинг", "Глина для укладки 100 г", 90000),
    ("Стайлинг", "Паста матовая 75 г", 85000),
    ("Стайлинг", "Спрей с морской солью", 75000),
    ("Аксессуары", "Расчёска деревянная", 35000),
    ("Аксессуары", "Подарочный сертификат", 200000),
]


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init():
    with connect() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS services (id INTEGER PRIMARY KEY, title TEXT, price INTEGER, minutes INTEGER);
            CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, category TEXT, title TEXT, price INTEGER);
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY, user_id INTEGER, service_id INTEGER, day TEXT, time TEXT,
                name TEXT, phone TEXT, status TEXT DEFAULT 'new', created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, lang TEXT);
            CREATE TABLE IF NOT EXISTS cart (user_id INTEGER, product_id INTEGER, qty INTEGER, PRIMARY KEY (user_id, product_id));
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY, user_id INTEGER, items TEXT, total INTEGER, name TEXT, phone TEXT,
                address TEXT, status TEXT DEFAULT 'new', created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        if not c.execute("SELECT 1 FROM services").fetchone():
            c.executemany("INSERT INTO services (title, price, minutes) VALUES (?, ?, ?)", SERVICES)
        if not c.execute("SELECT 1 FROM products").fetchone():
            c.executemany("INSERT INTO products (category, title, price) VALUES (?, ?, ?)", PRODUCTS)


def get_lang(user_id):
    with connect() as c:
        row = c.execute("SELECT lang FROM users WHERE user_id = ?", (user_id,)).fetchone()
    return row["lang"] if row else None


def set_lang(user_id, lang):
    with connect() as c:
        c.execute(
            "INSERT INTO users (user_id, lang) VALUES (?, ?) ON CONFLICT(user_id) DO UPDATE SET lang = excluded.lang",
            (user_id, lang),
        )


def services():
    with connect() as c:
        return c.execute("SELECT * FROM services ORDER BY id").fetchall()


def service(service_id):
    with connect() as c:
        return c.execute("SELECT * FROM services WHERE id = ?", (service_id,)).fetchone()


def busy_times(day):
    with connect() as c:
        rows = c.execute("SELECT time FROM bookings WHERE day = ? AND status != 'cancelled'", (day,)).fetchall()
    return {r["time"] for r in rows}


def add_booking(user_id, service_id, day, time, name, phone):
    with connect() as c:
        cur = c.execute(
            "INSERT INTO bookings (user_id, service_id, day, time, name, phone) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, service_id, day, time, name, phone),
        )
        return cur.lastrowid


def booking(booking_id):
    with connect() as c:
        return c.execute(
            "SELECT b.*, s.title AS service, s.price FROM bookings b JOIN services s ON s.id = b.service_id WHERE b.id = ?",
            (booking_id,),
        ).fetchone()


def user_bookings(user_id, today):
    with connect() as c:
        return c.execute(
            "SELECT b.*, s.title AS service FROM bookings b JOIN services s ON s.id = b.service_id "
            "WHERE b.user_id = ? AND b.day >= ? AND b.status != 'cancelled' ORDER BY b.day, b.time",
            (user_id, today),
        ).fetchall()


def bookings_for(day):
    with connect() as c:
        return c.execute(
            "SELECT b.*, s.title AS service FROM bookings b JOIN services s ON s.id = b.service_id "
            "WHERE b.day = ? AND b.status != 'cancelled' ORDER BY b.time",
            (day,),
        ).fetchall()


def set_booking_status(booking_id, status):
    with connect() as c:
        c.execute("UPDATE bookings SET status = ? WHERE id = ?", (status, booking_id))


def categories():
    with connect() as c:
        return [r["category"] for r in c.execute("SELECT DISTINCT category FROM products ORDER BY id")]


def products(category):
    with connect() as c:
        return c.execute("SELECT * FROM products WHERE category = ? ORDER BY id", (category,)).fetchall()


def product(product_id):
    with connect() as c:
        return c.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()


def cart_add(user_id, product_id, delta=1):
    with connect() as c:
        c.execute(
            "INSERT INTO cart (user_id, product_id, qty) VALUES (?, ?, ?) "
            "ON CONFLICT(user_id, product_id) DO UPDATE SET qty = qty + excluded.qty",
            (user_id, product_id, delta),
        )
        c.execute("DELETE FROM cart WHERE qty <= 0")


def cart(user_id):
    with connect() as c:
        return c.execute(
            "SELECT p.id, p.title, p.price, c.qty FROM cart c JOIN products p ON p.id = c.product_id WHERE c.user_id = ? ORDER BY p.id",
            (user_id,),
        ).fetchall()


def cart_clear(user_id):
    with connect() as c:
        c.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))


def add_order(user_id, items, total, name, phone, address):
    with connect() as c:
        cur = c.execute(
            "INSERT INTO orders (user_id, items, total, name, phone, address) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, items, total, name, phone, address),
        )
        return cur.lastrowid


def order(order_id):
    with connect() as c:
        return c.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()


def set_order_status(order_id, status):
    with connect() as c:
        c.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))


def new_orders():
    with connect() as c:
        return c.execute("SELECT * FROM orders WHERE status = 'new' ORDER BY id DESC LIMIT 10").fetchall()
