import sqlite3
from pathlib import Path

DB_PATH = Path("data/fitness.db")


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS nutrition (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            meal TEXT,
            food TEXT NOT NULL,
            quantity REAL,
            calories REAL,
            protein REAL,
            carbs REAL,
            fat REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            sport TEXT NOT NULL,
            duration REAL,
            distance REAL,
            calories_burned REAL,
            notes TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS periods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            start_date DATE NOT NULL,
            end_date DATE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cycle_settings (
            key TEXT PRIMARY KEY,
            value INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS hobbies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            hobby TEXT NOT NULL,
            duration REAL,
            notes TEXT
        )
    """)

    conn.commit()
    conn.close()


def execute_query(query, params=()):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(query, params)

    conn.commit()
    conn.close()


def fetch_data(query, params=()):
    conn = get_connection()

    import pandas as pd

    df = pd.read_sql_query(query, conn, params=params)

    conn.close()
    return df