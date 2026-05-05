# correction/self_corrector.py

from app.config import MAX_CORRECTION_ATTEMPTS, TOP_K_SCHEMA_DOCS
from vectorstore.faiss_store import FAISSSchemaStore
from llm.intent_detector import IntentDetector
from llm.sql_generator import SQLGenerator
from sql_engine.validator import SQLValidator
from sql_engine.executor import SQLExecutor


class SelfCorrectingTextToSQL:
    def __init__(self):
        self.intent_detector = IntentDetector()
        self.schema_store = FAISSSchemaStore()
        self.sql_generator = SQLGenerator()
        self.validator = SQLValidator()
        self.executor = SQLExecutor()

    def get_schema_context(self, question):
        relevant_docs = self.schema_store.search(
            question,
            top_k=TOP_K_SCHEMA_DOCS
        )

        return "\n\n".join(
            [doc["content"] for doc in relevant_docs]
        )

    def run(self, question, max_corrections=MAX_CORRECTION_ATTEMPTS):
        intent_info = self.intent_detector.detect(question)

        schema_context = self.get_schema_context(question)

        original_sql = self.sql_generator.generate_sql(
            question=question,
            schema_context=schema_context,
            intent_info=intent_info
        )

        current_sql = original_sql

        correction_history = []

        is_valid, error = self.validator.validate(current_sql)

        correction_attempts = 0

        while not is_valid and correction_attempts < max_corrections:
            corrected_sql = self.sql_generator.correct_sql(
                question=question,
                schema_context=schema_context,
                intent_info=intent_info,
                failed_sql=current_sql,
                error_message=error
            )

            correction_history.append({
                "attempt": correction_attempts + 1,
                "wrong_sql": current_sql,
                "error": error,
                "corrected_sql": corrected_sql
            })

            current_sql = corrected_sql

            is_valid, error = self.validator.validate(current_sql)

            correction_attempts += 1

        if not is_valid:
            return {
                "success": False,
                "question": question,
                "intent": intent_info,
                "schema_context": schema_context,
                "original_sql": original_sql,
                "final_sql": current_sql,
                "correction_history": correction_history,
                "error": error,
                "data": None
            }

        result_df = self.executor.execute(current_sql)

        return {
            "success": True,
            "question": question,
            "intent": intent_info,
            "schema_context": schema_context,
            "original_sql": original_sql,
            "final_sql": current_sql,
            "correction_history": correction_history,
            "error": None,
            "data": result_df
        }


if __name__ == "__main__":
    pipeline = SelfCorrectingTextToSQL()

    response = pipeline.run(
        "Show top 5 customers who spent the most money"
    )

    print("Success:", response["success"])
    print("Intent:", response["intent"])
    print("Original SQL:", response["original_sql"])
    print("Final SQL:", response["final_sql"])
    print("Correction History:", response["correction_history"])

    if response["success"]:
        print(response["data"])
    else:
        print(response["error"])