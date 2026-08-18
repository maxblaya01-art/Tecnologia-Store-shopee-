import os, sqlite3, time

DB = os.path.join(os.path.dirname(__file__), "products.db")

def _conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, price TEXT, image TEXT, url TEXT, created INTEGER
    )""")
    c.commit()
    return c

def save_product(name, price, image, url):
    c = _conn()
    c.execute("INSERT INTO products(name,price,image,url,created) VALUES(?,?,?,?,?)",
              (name, price, image, url, int(time.time())))
    c.commit(); c.close()

def get_products():
    c = _conn()
    rows = [dict(x) for x in c.execute(
        "SELECT name,price,image,url FROM products ORDER BY id DESC LIMIT 100"
    ).fetchall()]
    c.close()
    return rows

def clear_history():
    c = _conn()
    c.execute("DELETE FROM products")
    c.commit(); c.close()
