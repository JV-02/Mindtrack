import sqlite3
from pathlib import Path
from datetime import datetime
import sys

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "prisma" / "dev.db"

def human(ts):
    if ts is None:
        return None
    try:
        # Prisma stores ms since epoch
        return datetime.fromtimestamp(int(ts) / 1000).isoformat()
    except Exception:
        return str(ts)

def main():
    if not DB_PATH.exists():
        print(f"Database not found at {DB_PATH}")
        sys.exit(1)

    conn = sqlite3.connect(str(DB_PATH))
    cur = conn.execute("SELECT id, checksum, finished_at, migration_name, logs, rolled_back_at, started_at, applied_steps_count FROM _prisma_migrations ORDER BY started_at;")
    rows = cur.fetchall()
    if not rows:
        print("No migrations found.")
        return

    for r in rows:
        id, checksum, finished_at, migration_name, logs, rolled_back_at, started_at, applied_steps_count = r
        print("---")
        print(f"id: {id}")
        print(f"migration_name: {migration_name}")
        print(f"checksum: {checksum}")
        print(f"applied_steps_count: {applied_steps_count}")
        print(f"started_at: {human(started_at)} ({started_at})")
        print(f"finished_at: {human(finished_at)} ({finished_at})")
        print(f"rolled_back_at: {human(rolled_back_at)}")
        print("logs:")
        print(logs if logs is not None else "(null)")

    # Also show migration sql file if present
    migrations_dir = ROOT / "prisma" / "migrations"
    if migrations_dir.exists():
        for m in migrations_dir.iterdir():
            sql_file = m / "migration.sql"
            if sql_file.exists():
                print("\nMigration SQL from:", sql_file)
                print(sql_file.read_text())

if __name__ == '__main__':
    main()
