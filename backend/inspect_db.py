# backend/inspect_db.py
import sqlite3

con = sqlite3.connect("app.db")
tables = [r[0] for r in con.execute(
    "SELECT name FROM sqlite_master WHERE type='table'")]
print("tables:", tables)

for t in ("users", "calendars"):
    try:
        rows = con.execute(f"SELECT * FROM {t}").fetchall()
        print(f"\n[{t}] {len(rows)} rows")
        for r in rows:
            print("  ", r)
    except Exception as e:
        print(f"[{t}] error: {e}")