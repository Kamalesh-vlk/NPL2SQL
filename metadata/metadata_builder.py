# metadata/metadata_builder.py

"""
Converts database schema into text documents.

WHY THIS FILE IS USED:
- Vector databases store text embeddings.
- So we convert tables, columns, and relationships into readable text.
"""

import json

from app.config import METADATA_PATH
from database.schema_reader import get_full_schema


def build_metadata_documents():
    """
    Converts schema dictionary into text documents.

    Each table becomes one document.
    Later, these documents are embedded and stored in FAISS.
    """

    schema = get_full_schema()
    documents = []

    for table_name, details in schema.items():
        columns = details["columns"]
        foreign_keys = details["foreign_keys"]

        column_lines = []

        for col in columns:
            pk_text = "PRIMARY KEY" if col["is_primary_key"] else ""
            not_null_text = "NOT NULL" if col["not_null"] else ""

            column_lines.append(
                f"- {col['column_name']} ({col['data_type']}) "
                f"{pk_text} {not_null_text}".strip()
            )

        fk_lines = []

        for fk in foreign_keys:
            fk_lines.append(
                f"- {fk['from_column']} references "
                f"{fk['to_table']}.{fk['to_column']}"
            )

        document_text = f"""
Table name: {table_name}

Columns:
{chr(10).join(column_lines)}

Foreign key relationships:
{chr(10).join(fk_lines) if fk_lines else "No foreign keys found."}

Purpose:
This table stores information related to {table_name}.
""".strip()

        documents.append({
            "table_name": table_name,
            "content": document_text
        })

    return documents


def save_metadata_documents():
    """
    Saves metadata documents into metadata_store.json.
    """

    documents = build_metadata_documents()

    METADATA_PATH.parent.mkdir(exist_ok=True)

    with open(METADATA_PATH, "w", encoding="utf-8") as file:
        json.dump(documents, file, indent=4)

    print(f"Metadata saved successfully at: {METADATA_PATH}")
    print(f"Total documents created: {len(documents)}")


if __name__ == "__main__":
    save_metadata_documents()