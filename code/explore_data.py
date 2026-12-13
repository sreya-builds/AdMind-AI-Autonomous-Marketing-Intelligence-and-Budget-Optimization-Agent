from pathlib import Path
import sqlite3

# Get project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset directory
DATASET_DIR = BASE_DIR / "dataset"

print("\n========== DATASET EXPLORATION ==========\n")

# Find all SQLite databases
for db_path in sorted(DATASET_DIR.glob("*.sqlite")):

    print(f"\nDATABASE: {db_path.name}")
    print("-" * 60)

    # Connect to database
    with sqlite3.connect(db_path) as conn:

        # Get all tables
        tables = conn.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
            """
        ).fetchall()

        # Explore each table
        for (table_name,) in tables:

            print(f"\nTABLE: {table_name}")

            # Get column information
            columns = conn.execute(
                f'PRAGMA table_info("{table_name}")'
            ).fetchall()

            for column in columns:
                print(
                    f"  {column[1]} ({column[2]})"
                )

            # Count records
            count = conn.execute(
                f'SELECT COUNT(*) FROM "{table_name}"'
            ).fetchone()[0]

            print(f"TOTAL RECORDS: {count}")

print("\n========== EXPLORATION COMPLETED ==========")