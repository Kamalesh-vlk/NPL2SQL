# database/schema_reader.py

"""
Reads database schema metadata.

WHY THIS FILE IS USED:
- Text-to-SQL needs to know real table names and column names.
- This prevents the LLM from inventing wrong columns.
"""

from database.db import get_connection


def get_table_names():
    """
    Returns all user-created table names from SQLite.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
    """)

    tables = [row["name"] for row in cursor.fetchall()]

    conn.close()

    return tables


def get_table_columns(table_name):
    """
    Returns column details for a specific table.

    PRAGMA table_info gives:
    - column name
    - data type
    - primary key info
    - not null info
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(f"PRAGMA table_info({table_name})")

    columns = cursor.fetchall()

    conn.close()

    return [
        {
            "column_name": col["name"],
            "data_type": col["type"],
            "is_primary_key": bool(col["pk"]),
            "not_null": bool(col["notnull"]),
        }
        for col in columns
    ]


def get_foreign_keys(table_name):
    """
    Returns foreign key relationships for a table.

    WHY FOREIGN KEYS ARE IMPORTANT:
    - They tell the LLM how tables should be joined.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(f"PRAGMA foreign_key_list({table_name})")

    foreign_keys = cursor.fetchall()

    conn.close()

    return [
        {
            "from_column": fk["from"],
            "to_table": fk["table"],
            "to_column": fk["to"],
        }
        for fk in foreign_keys
    ]


def get_full_schema():
    """
    Builds complete schema metadata for all tables.
    """

    schema = {}

    for table in get_table_names():
        schema[table] = {
            "columns": get_table_columns(table),
            "foreign_keys": get_foreign_keys(table),
        }

    return schema


if __name__ == "__main__":
    schema = get_full_schema()

    for table_name, details in schema.items():
        print(f"\nTable: {table_name}")

        print("Columns:")
        for column in details["columns"]:
            print(
                f"  - {column['column_name']} "
                f"({column['data_type']}) "
                f"PK={column['is_primary_key']}"
            )

        print("Foreign Keys:")
        if details["foreign_keys"]:
            for fk in details["foreign_keys"]:
                print(
                    f"  - {fk['from_column']} "
                    f"-> {fk['to_table']}.{fk['to_column']}"
                )
        else:
            print("  - None")