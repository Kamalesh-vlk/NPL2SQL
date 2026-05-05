# correction/self_corrector.py

"""
Self-correcting Text-to-SQL pipeline.

WHY THIS FILE IS USED:
This is the core project flow.

Flow:
1. User asks question
2. Retrieve relevant schema using FAISS
3. Generate SQL
4. Validate SQL
5. If SQL fails, correct it
6. Execute SQL
7. Return result
"""

from app.config import MAX_CORRECTION_ATTEMPTS, TOP_K_SCHEMA_DOCS
from vectorstore.faiss_store import FAISSSchemaStore
from llm.sql_generator import SQLGenerator
from sql_engine.validator import SQLValidator
from sql_engine.executor import SQLExecutor


class SelfCorrectingTextToSQL:
    """
    Main pipeline class.
    """

    def __init__(self):
        self.schema_store = FAISSSchemaStore()
        self.sql_generator = SQLGenerator()
        self.validator = SQLValidator()
        self.executor = SQLExecutor()

    def get_schema_context(self, question):
        """
        Retrieves relevant schema documents.

        WHY:
        Instead of giving full schema to LLM,
        we give only relevant tables.
        """

        relevant_docs = self.schema_store.search(
            question,
            top_k=TOP_K_SCHEMA_DOCS
        )

        schema_context = "\n\n".join(
            [doc["content"] for doc in relevant_docs]
        )

        return schema_context

    def run(self, question, max_corrections=MAX_CORRECTION_ATTEMPTS):
        """
        Runs the full Text-to-SQL workflow.
        """

        schema_context = self.get_schema_context(question)

        sql_query = self.sql_generator.generate_sql(
            question=question,
            schema_context=schema_context
        )

        print("\nGenerated SQL:")
        print(sql_query)

        is_valid, error = self.validator.validate(sql_query)

        correction_attempts = 0

        while not is_valid and correction_attempts < max_corrections:
            print("\nSQL Error:")
            print(error)

            print("\nTrying correction...")

            sql_query = self.sql_generator.correct_sql(
                question=question,
                schema_context=schema_context,
                failed_sql=sql_query,
                error_message=error
            )

            print("\nCorrected SQL:")
            print(sql_query)

            is_valid, error = self.validator.validate(sql_query)

            correction_attempts += 1

        if not is_valid:
            return {
                "success": False,
                "question": question,
                "sql": sql_query,
                "error": error,
                "data": None
            }

        result_df = self.executor.execute(sql_query)

        return {
            "success": True,
            "question": question,
            "sql": sql_query,
            "error": None,
            "data": result_df
        }


if __name__ == "__main__":
    pipeline = SelfCorrectingTextToSQL()

    response = pipeline.run(
        "Which products generate the highest sales?"
    )

    print("\nSuccess:", response["success"])
    print("\nSQL:")
    print(response["sql"])

    if response["success"]:
        print("\nResult:")
        print(response["data"])
    else:
        print("\nError:")
        print(response["error"])