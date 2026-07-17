import sqlite3
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "prisma" / "dev.db"

def list_tables(conn):
    cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    return [row[0] for row in cur.fetchall()]

def dump_table(conn, table, limit=100):
    cur = conn.execute(f"SELECT * FROM '{table}' LIMIT ?", (limit,))
    cols = [d[0] for d in cur.description]
    rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    return rows

def main():
    if not DB_PATH.exists():
        print(f"Database not found at {DB_PATH}")
        sys.exit(1)

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    if len(sys.argv) > 1:
        table = sys.argv[1]
        rows = dump_table(conn, table)
        print(json.dumps({table: rows}, default=str, indent=2))
        return

    tables = list_tables(conn)
    out = {}
    for t in tables:
        out[t] = dump_table(conn, t)

    print(json.dumps(out, default=str, indent=2))

if __name__ == '__main__':
    main()
