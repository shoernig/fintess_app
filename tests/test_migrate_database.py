import sqlite3
import unittest

from src.database import TABLE_COLUMNS
from src.migrate_database import load_source_rows_from_bytes


class LoadSourceRowsFromBytesTests(unittest.TestCase):
    def test_loads_records_and_converts_dates(self):
        with sqlite3.connect(":memory:") as source:
            for table, columns in TABLE_COLUMNS.items():
                definitions = ", ".join(
                    f'"{column}" '
                    + ("INTEGER" if column == "id" else "TEXT")
                    for column in columns
                )
                source.execute(f'CREATE TABLE "{table}" ({definitions})')
            source.execute(
                "INSERT INTO nutrition VALUES "
                '(1, "2026-01-02", "Lunch", "Test food", 1, 10, 2, 3, 4)'
            )
            source_data = source.serialize()

        rows = load_source_rows_from_bytes(source_data)

        self.assertEqual(rows["nutrition"][0]["date"].isoformat(), "2026-01-02")
        self.assertEqual(rows["nutrition"][0]["food"], "Test food")

    def test_rejects_non_sqlite_uploads(self):
        with self.assertRaises(sqlite3.DatabaseError):
            load_source_rows_from_bytes(b"not a SQLite database")


if __name__ == "__main__":
    unittest.main()
