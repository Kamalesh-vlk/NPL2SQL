# llm/prompt_templates.py

"""
Prompt templates used by the SQL generator.

WHY THIS FILE IS USED:
- Prompts should be separated from logic.
- This makes SQL behavior easier to tune later.
"""

TEXT_TO_SQL_PROMPT = """
You are an expert SQLite SQL generator.

Your task:
Convert the user's natural language question into a valid SQLite SQL query.

Rules:
1. Use only the tables and columns provided in the schema context.
2. Do not invent table names.
3. Do not invent column names.
4. Generate only SELECT queries.
5. Do not generate INSERT, UPDATE, DELETE, DROP, ALTER, or CREATE queries.
6. Use SQLite syntax only.
7. Return only the SQL query. No explanation.

Schema Context:
{schema_context}

User Question:
{question}

SQL Query:
"""


SELF_CORRECTION_PROMPT = """
You are an expert SQLite SQL fixer.

The previous SQL query failed.

Your task:
Fix the SQL query using only the schema context and error message.

Rules:
1. Use only the tables and columns provided in the schema context.
2. Do not invent table names.
3. Do not invent column names.
4. Generate only SELECT queries.
5. Use SQLite syntax only.
6. Return only the corrected SQL query. No explanation.

Schema Context:
{schema_context}

User Question:
{question}

Failed SQL:
{failed_sql}

SQL Error:
{error_message}

Corrected SQL Query:
"""