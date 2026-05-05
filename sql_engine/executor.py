# sql_engine/executor.py

"""
SQL executor.

WHY THIS FILE IS USED:
- Runs validated SQL queries.
- Returns output as pandas DataFrame.
"""

import pandas as pd

from database.db import get_connection


class SQLExecutor:
    """
    Executes valid SELECT SQL queries.
    """

    def execute(self, sql_query):
        """
        Executes SQL and returns a DataFrame.

        WHY DataFrame:
        - Easy to display in Streamlit.
        - Easy to convert into JSON for FastAPI.
        """

        conn = get_connection()

        try:
            df = pd.read_sql_query(sql_query, conn)
            return df

        finally:
            conn.close()


if __name__ == "__main__":
    executor = SQLExecutor()

    sql = """
SELECT product_name, category, price
FROM products
LIMIT 10;
"""

    result = executor.execute(sql)

    print(result)