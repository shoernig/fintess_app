import argparse
import sqlite3
import tomllib
from datetime import date
from pathlib import Path
from typing import Any

from sqlalchemy import create_engine, text

from src.database import (
    DATE_COLUMNS,
    IDENTITY_TABLES,
    SCHEMA_STATEMENTS,
    TABLE_COLUMNS,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = PROJECT_ROOT / "data" / "fitness.db"
SECRETS_PATH = PROJECT_ROOT / ".streamlit" / "secrets.toml"
REQUIRED_SOURCE_TABLES = {"nutrition", "activities", "hobbies"}
OPTIONAL_SOURCE_COLUMNS = {"feedback", "mood_after"}


def _read_source_rows(
    source: sqlite3.Connection,
) -> dict[str, list[dict[str, Any]]]:
    existing_tables = {
        row[0]
        for row in source.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        )
    }
    missing_required = REQUIRED_SOURCE_TABLES - existing_tables
    if missing_required:
        raise RuntimeError(
            "SQLite database is missing required tables: "
            + ", ".join(sorted(missing_required))
        )

    table_rows = {}
    for table, columns in TABLE_COLUMNS.items():
        if table not in existing_tables:
            print(f"SQLite table {table!r} is absent; skipping it.")
            table_rows[table] = []
            continue

        source_columns = {
            row[1]
            for row in source.execute(f'PRAGMA table_info("{table}")')
        }
        missing_columns = [
            column for column in columns if column not in source_columns
        ]
        unsupported_missing_columns = [
            column
            for column in missing_columns
            if column not in OPTIONAL_SOURCE_COLUMNS
        ]
        if unsupported_missing_columns:
            raise RuntimeError(
                f"SQLite table {table!r} is missing required columns: "
                + ", ".join(unsupported_missing_columns)
            )

        selected_source_columns = [
            column for column in columns if column in source_columns
        ]
        selected_columns = ", ".join(
            f'"{column}"' for column in selected_source_columns
        )
        ordering = "id" if "id" in columns else "key"
        cursor = source.execute(
            f'SELECT {selected_columns} FROM "{table}" ORDER BY "{ordering}"'
        )
        table_rows[table] = []
        for result in cursor.fetchall():
            row = dict(zip(selected_source_columns, result))
            for column in missing_columns:
                row[column] = "none"
            for column in DATE_COLUMNS.get(table, ()):
                if row[column] is not None:
                    row[column] = date.fromisoformat(str(row[column])[:10])
            table_rows[table].append(row)

    return table_rows


def load_source_rows(source_path: Path) -> dict[str, list[dict[str, Any]]]:
    source_uri = f"{source_path.resolve().as_uri()}?mode=ro"
    with sqlite3.connect(source_uri, uri=True) as source:
        return _read_source_rows(source)


def load_source_rows_from_bytes(
    source_data: bytes,
) -> dict[str, list[dict[str, Any]]]:
    with sqlite3.connect(":memory:") as source:
        source.deserialize(source_data)
        return _read_source_rows(source)


def load_database_url() -> str:
    with SECRETS_PATH.open("rb") as secrets_file:
        secrets = tomllib.load(secrets_file)
    return secrets["connections"]["supabase"]["url"]


def migrate_rows(
    table_rows: dict[str, list[dict[str, Any]]],
    database_url: str,
) -> dict[str, int]:
    engine = create_engine(database_url, pool_pre_ping=True)

    try:
        with engine.begin() as connection:
            for statement in SCHEMA_STATEMENTS:
                connection.exec_driver_sql(statement)

            nonempty_tables = []
            for table in TABLE_COLUMNS:
                row_count = connection.execute(
                    text(f'SELECT COUNT(*) FROM "{table}"')
                ).scalar_one()
                if row_count:
                    nonempty_tables.append(table)
            if nonempty_tables:
                raise RuntimeError(
                    "Supabase tables are not empty; import stopped without "
                    "changing data: " + ", ".join(nonempty_tables)
                )

            for table, columns in TABLE_COLUMNS.items():
                rows = table_rows[table]
                if not rows:
                    continue

                selected_columns = ", ".join(
                    f'"{column}"' for column in columns
                )
                parameters = ", ".join(f":{column}" for column in columns)
                connection.execute(
                    text(
                        f'INSERT INTO "{table}" ({selected_columns}) '
                        f"VALUES ({parameters})"
                    ),
                    rows,
                )

            for table in IDENTITY_TABLES:
                connection.execute(
                    text(
                        "SELECT setval("
                        f"pg_get_serial_sequence('public.{table}', 'id'), "
                        f"COALESCE(MAX(id), 1), MAX(id) IS NOT NULL"
                        f') FROM "{table}"'
                    )
                )
    finally:
        engine.dispose()

    return {table: len(rows) for table, rows in table_rows.items()}


def migrate(source_path: Path, database_url: str) -> dict[str, int]:
    table_rows = load_source_rows(source_path)
    return migrate_rows(table_rows, database_url)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Import the local SQLite database into Supabase PostgreSQL."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE,
        help=f"SQLite file to import (default: {DEFAULT_SOURCE})",
    )
    parser.add_argument(
        "--confirm",
        action="store_true",
        help="confirm writing personal records to the configured Supabase database",
    )
    args = parser.parse_args()

    if not args.confirm:
        parser.error("use --confirm to authorize writing records to Supabase")
    if not args.source.is_file():
        parser.error(f"SQLite database not found: {args.source}")

    try:
        database_url = load_database_url()
    except FileNotFoundError:
        parser.error(
            f"Configure the Supabase URL in {SECRETS_PATH} before importing."
        )
    except KeyError as error:
        parser.error(
            "Expected [connections.supabase] url in "
            f"{SECRETS_PATH}; missing key {error}."
        )

    imported_rows = migrate(args.source, database_url)
    for table, row_count in imported_rows.items():
        print(f"{table}: {row_count} rows imported")
    print("Import complete. The original SQLite database was not modified.")


if __name__ == "__main__":
    main()
