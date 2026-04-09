import sqlite3
from datetime import datetime

DB = "plates.db"

# ---------- INIT DB ----------
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS logs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate TEXT,
        time TEXT
    )
    """)

    conn.commit()
    conn.close()


# ---------- DELETE OLD RECORDS ----------
def delete_old(days=7):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute(
        "DELETE FROM logs WHERE time < datetime('now','-{} day')".format(days)
    )

    conn.commit()
    conn.close()


# ---------- LIMIT DB SIZE ----------
def limit_db(limit=1000):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
        DELETE FROM logs
        WHERE id NOT IN (
            SELECT id FROM logs
            ORDER BY id DESC
            LIMIT ?
        )
    """, (limit,))

    conn.commit()
    conn.close()


# ---------- LOG PLATE ----------
def log_plate(plate):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute(
        "INSERT INTO logs (plate,time) VALUES (?,?)",
        (plate, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )

    conn.commit()
    conn.close()

    # Auto maintenance
    delete_old(7)
    limit_db(1000)


# ---------- GET LOGS ----------
def get_logs():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("SELECT * FROM logs ORDER BY id DESC")
    data = c.fetchall()

    conn.close()
    return data


# ---------- STATS ----------
def get_stats():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    total = c.execute(
        "SELECT COUNT(*) FROM logs"
    ).fetchone()[0]

    unique = c.execute(
        "SELECT COUNT(DISTINCT plate) FROM logs"
    ).fetchone()[0]

    conn.close()
    return total, unique
