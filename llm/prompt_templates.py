# llm/prompt_templates.py

"""
Prompt templates for SQL generation and correction.
"""

TEXT_TO_SQL_PROMPT = """
You are an expert SQLite Text-to-SQL generator.

Task:
Convert the user question into a valid SQLite SELECT query.

Detected Intent:
{intent}

Intent Reason:
{intent_reason}

Schema Context:
{schema_context}

User Question:
{question}

Rules:
1. Use only the tables and columns shown in Schema Context.
2. Do not invent table names.
3. Do not invent column names.
4. Generate only SELECT queries.
5. Do not generate INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE, or REPLACE.
6. Use valid SQLite syntax.
7. Use proper JOINs based on foreign key relationships.
8. Return only SQL. No markdown. No explanation.

SQL Query:
"""


SELF_CORRECTION_PROMPT = """
You are an expert SQLite SQL correction assistant.

The previous SQL query failed during validation.

Your task:
Compare the failed SQL with the schema context and error message.
Then generate a corrected SQLite SELECT query.

Detected Intent:
{intent}

Intent Reason:
{intent_reason}

Schema Context:
{schema_context}

User Question:
{question}

Failed SQL:
{failed_sql}

Database Error:
{error_message}

Rules:
1. Use only the tables and columns shown in Schema Context.
2. Fix the exact table/column/syntax issue from the error.
3. Generate only SELECT queries.
4. Use valid SQLite syntax.
5. Return only corrected SQL. No markdown. No explanation.

Corrected SQL Query:
"""