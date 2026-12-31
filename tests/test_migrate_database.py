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
            source.execute(
                "INSERT INTO activities "
                "(id, date, sport, feedback, mood_after) "
                "VALUES (1, '2026-01-03', 'Padel', 'good', 'better')"
            )
            source.execute(
                "INSERT INTO hobbies "
                "(id, date, hobby, feedback, mood_after) "
                "VALUES (1, '2026-01-04', 'Malen', 'bad', 'worse')"
            )
            source_data = source.serialize()

        rows = load_source_rows_from_bytes(source_data)

        self.assertEqual(rows["nutrition"][0]["date"].isoformat(), "2026-01-02")
        self.assertEqual(rows["nutrition"][0]["food"], "Test food")
        self.assertEqual(rows["activities"][0]["feedback"], "good")
        self.assertEqual(rows["activities"][0]["mood_after"], "better")
        self.assertEqual(rows["hobbies"][0]["feedback"], "bad")
        self.assertEqual(rows["hobbies"][0]["mood_after"], "worse")

    def test_defaults_feedback_for_older_database_schema(self):
        with sqlite3.connect(":memory:") as source:
            for table, columns in TABLE_COLUMNS.items():
                source_columns = [
                    column
                    for column in columns
                    if column not in {"feedback", "mood_after"}
                ]
                definitions = ", ".join(
                    f'"{column}" '
                    + ("INTEGER" if column == "id" else "TEXT")
                    for column in source_columns
                )
                source.execute(f'CREATE TABLE "{table}" ({definitions})')
            source.execute(
                "INSERT INTO activities (id, date, sport) "
                "VALUES (1, '2026-01-03', 'Padel')"
            )
            source.execute(
                "INSERT INTO hobbies (id, date, hobby) "
                "VALUES (1, '2026-01-04', 'Malen')"
            )
            source_data = source.serialize()

        rows = load_source_rows_from_bytes(source_data)

        self.assertEqual(rows["activities"][0]["feedback"], "none")
        self.assertEqual(rows["activities"][0]["mood_after"], "none")
        self.assertEqual(rows["hobbies"][0]["feedback"], "none")
        self.assertEqual(rows["hobbies"][0]["mood_after"], "none")

    def test_rejects_non_sqlite_uploads(self):
        with self.assertRaises(sqlite3.DatabaseError):
            load_source_rows_from_bytes(b"not a SQLite database")


if __name__ == "__main__":
    unittest.main()
