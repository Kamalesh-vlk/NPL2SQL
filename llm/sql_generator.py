# llm/sql_generator.py

"""
SQL generation module.

Supports:
1. rules  - local rule-based generation
2. gemini - Gemini LLM generation
"""

from app.config import LLM_PROVIDER, GEMINI_API_KEY, LLM_MODEL_NAME
from llm.prompt_templates import TEXT_TO_SQL_PROMPT, SELF_CORRECTION_PROMPT


class SQLGenerator:
    """
    Generates and corrects SQL.
    """

    def __init__(self):
        self.provider = LLM_PROVIDER

        if self.provider == "gemini":
            if not GEMINI_API_KEY:
                raise ValueError("GEMINI_API_KEY is missing in .env")

            import google.generativeai as genai

            genai.configure(api_key=GEMINI_API_KEY)
            self.model = genai.GenerativeModel(LLM_MODEL_NAME)
        else:
            self.model = None

    def generate_sql(self, question, schema_context, intent_info):
        """
        Generate SQL using selected provider.
        """

        if self.provider == "gemini":
            return self.generate_with_gemini(
                question=question,
                schema_context=schema_context,
                intent_info=intent_info
            )

        return self.generate_with_rules(question)

    def correct_sql(
        self,
        question,
        schema_context,
        intent_info,
        failed_sql,
        error_message
    ):
        """
        Correct failed SQL using selected provider.
        """

        if self.provider == "gemini":
            return self.correct_with_gemini(
                question=question,
                schema_context=schema_context,
                intent_info=intent_info,
                failed_sql=failed_sql,
                error_message=error_message
            )

        return self.generate_with_rules(question)

    def generate_with_gemini(self, question, schema_context, intent_info):
        """
        Generate SQL using Gemini.
        """

        prompt = TEXT_TO_SQL_PROMPT.format(
            question=question,
            schema_context=schema_context,
            intent=intent_info["intent"],
            intent_reason=intent_info["reason"]
        )

        response = self.model.generate_content(prompt)

        return self.clean_sql(response.text)

    def correct_with_gemini(
        self,
        question,
        schema_context,
        intent_info,
        failed_sql,
        error_message
    ):
        """
        Correct SQL using Gemini.
        """

        prompt = SELF_CORRECTION_PROMPT.format(
            question=question,
            schema_context=schema_context,
            intent=intent_info["intent"],
            intent_reason=intent_info["reason"],
            failed_sql=failed_sql,
            error_message=error_message
        )

        response = self.model.generate_content(prompt)

        return self.clean_sql(response.text)

    def clean_sql(self, text):
        """
        Remove markdown formatting from LLM output.
        """

        text = text.strip()
        text = text.replace("```sql", "")
        text = text.replace("```", "")
        return text.strip()

    def generate_with_rules(self, question):
        """
        Local fallback SQL generator.

        Used when LLM_PROVIDER=rules.
        """

        q = question.lower()

        if "top" in q and "customer" in q and ("spent" in q or "money" in q):
            return """
SELECT 
    c.customer_name,
    SUM(oi.quantity * oi.unit_price) AS total_spent
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY c.customer_name
ORDER BY total_spent DESC
LIMIT 5;
""".strip()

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

        if "sales by city" in q or "revenue by city" in q or "city has highest revenue" in q:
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