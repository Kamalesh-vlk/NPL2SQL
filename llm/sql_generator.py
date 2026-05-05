# llm/sql_generator.py

"""
SQL generation module.

WHY THIS FILE IS USED:
- Converts user question into SQL.
- Currently supports rule-based SQL.
- Later can support Gemini / Bedrock / OpenAI.
"""

from app.config import LLM_PROVIDER, GEMINI_API_KEY, LLM_MODEL_NAME
from llm.prompt_templates import TEXT_TO_SQL_PROMPT, SELF_CORRECTION_PROMPT


class SQLGenerator:
    """
    SQL generator class.

    Current default:
    - rules

    Future:
    - gemini
    - bedrock
    - openai
    """

    def __init__(self):
        self.provider = LLM_PROVIDER

        # Gemini setup is optional.
        # It runs only when LLM_PROVIDER=gemini.
        if self.provider == "gemini":
            if not GEMINI_API_KEY:
                raise ValueError("GEMINI_API_KEY is missing in .env")

            import google.generativeai as genai

            genai.configure(api_key=GEMINI_API_KEY)
            self.model = genai.GenerativeModel(LLM_MODEL_NAME)
        else:
            self.model = None

    def generate_sql(self, question, schema_context):
        """
        Main SQL generation method.
        """

        if self.provider == "gemini":
            return self.generate_with_gemini(question, schema_context)

        return self.generate_with_rules(question)

    def correct_sql(self, question, schema_context, failed_sql, error_message):
        """
        Corrects failed SQL.

        With Gemini:
        - sends failed SQL and error message to LLM.

        With rules:
        - regenerates SQL from rules.
        """

        if self.provider == "gemini":
            return self.correct_with_gemini(
                question,
                schema_context,
                failed_sql,
                error_message
            )

        return self.generate_with_rules(question)

    def generate_with_gemini(self, question, schema_context):
        """
        Generates SQL using Gemini.
        """

        prompt = TEXT_TO_SQL_PROMPT.format(
            question=question,
            schema_context=schema_context
        )

        response = self.model.generate_content(prompt)

        return self.clean_sql(response.text)

    def correct_with_gemini(
        self,
        question,
        schema_context,
        failed_sql,
        error_message
    ):
        """
        Corrects SQL using Gemini.
        """

        prompt = SELF_CORRECTION_PROMPT.format(
            question=question,
            schema_context=schema_context,
            failed_sql=failed_sql,
            error_message=error_message
        )

        response = self.model.generate_content(prompt)

        return self.clean_sql(response.text)

    def clean_sql(self, text):
        """
        Cleans LLM output.

        WHY:
        LLMs may return:
        ```sql
        SELECT ...
        ```

        We need only pure SQL.
        """

        text = text.strip()

        text = text.replace("```sql", "")
        text = text.replace("```", "")

        return text.strip()

    def generate_with_rules(self, question):
        """
        Simple local rule-based SQL generator.

        WHY THIS EXISTS:
        - So project works without API keys.
        - Useful for testing full pipeline locally.
        """

        q = question.lower()

        if "top" in q and "product" in q:
            return """
SELECT 
    p.product_name,
    SUM(oi.quantity * oi.unit_price) AS total_sales
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.product_name
ORDER BY total_sales DESC
LIMIT 10;
""".strip()

        if "highest sales" in q or "most sales" in q:
            return """
SELECT 
    p.product_name,
    SUM(oi.quantity * oi.unit_price) AS total_sales
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.product_name
ORDER BY total_sales DESC
LIMIT 10;
""".strip()

        if "sales by city" in q or "revenue by city" in q:
            return """
SELECT 
    c.city,
    SUM(oi.quantity * oi.unit_price) AS total_revenue
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY c.city
ORDER BY total_revenue DESC;
""".strip()

        if "orders by status" in q:
            return """
SELECT 
    status,
    COUNT(*) AS total_orders
FROM orders
GROUP BY status
ORDER BY total_orders DESC;
""".strip()

        if "customer" in q and "most" in q and "spent" in q:
            return """
SELECT 
    c.customer_name,
    SUM(oi.quantity * oi.unit_price) AS total_spent
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY c.customer_name
ORDER BY total_spent DESC
LIMIT 10;
""".strip()

        if "category" in q and ("sales" in q or "revenue" in q):
            return """
SELECT 
    p.category,
    SUM(oi.quantity * oi.unit_price) AS total_revenue
FROM products p
JOIN order_items oi ON p.product_id = oi.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;
""".strip()

        if "total orders" in q:
            return "SELECT COUNT(*) AS total_orders FROM orders;"

        if "total customers" in q:
            return "SELECT COUNT(*) AS total_customers FROM customers;"

        if "total products" in q:
            return "SELECT COUNT(*) AS total_products FROM products;"

        return """
SELECT 
    p.product_name,
    SUM(oi.quantity * oi.unit_price) AS total_sales
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.product_name
ORDER BY total_sales DESC
LIMIT 10;
""".strip()


if __name__ == "__main__":
    generator = SQLGenerator()

    sql = generator.generate_sql(
        question="Which products generate the highest sales?",
        schema_context=""
    )

    print(sql)