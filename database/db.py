# database/db.py

"""
Database connection helper.

WHY THIS FILE IS USED:
- Instead of opening SQLite connections in every file,
  we keep one reusable function here.
"""

import sqlite3

from app.config import DB_PATH


def get_connection():
    """
    Creates and returns a SQLite database connection.

    WHY row_factory IS USED:
    - It allows accessing columns by name.
    - Example: row["table_name"] instead of row[0]
    """

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}. "
            "Run: python -m database.create_sample_db"
        )

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    return conn