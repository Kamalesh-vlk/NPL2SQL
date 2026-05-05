# sql_engine/validator.py

"""
SQL validator.

WHY THIS FILE IS USED:
- We should not directly execute LLM-generated SQL.
- First we check if it is safe and valid.
"""

from database.db import get_connection


class SQLValidator:
    """
    Validates SQL before execution.
    """

    def is_safe_select_query(self, sql_query):
        """
        Allows only SELECT queries.

        WHY:
        LLM-generated SQL may accidentally generate unsafe commands.
        We block write/delete/drop operations.
        """

        query = sql_query.strip().lower()

        blocked_keywords = [
            "insert",
            "update",
            "delete",
            "drop",
            "alter",
            "create",
            "truncate",
            "replace"
        ]

        if not query.startswith("select"):
            return False, "Only SELECT queries are allowed."

        for keyword in blocked_keywords:
            if keyword in query:
                return False, f"Blocked unsafe SQL keyword: {keyword}"

        return True, None

    def validate(self, sql_query):
        """
        Validates SQL syntax using EXPLAIN QUERY PLAN.

        WHY:
        This checks whether SQL is valid without fetching all rows.
        """

        safe, error = self.is_safe_select_query(sql_query)

        if not safe:
            return False, error

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute(f"EXPLAIN QUERY PLAN {sql_query}")

            conn.close()

            return True, None

        except Exception as e:
            return False, str(e)


if __name__ == "__main__":
    validator = SQLValidator()

    sql = """
SELECT product_name, price
FROM products
LIMIT 5;
"""

    is_valid, error = validator.validate(sql)

    print("Is valid:", is_valid)
    print("Error:", error)