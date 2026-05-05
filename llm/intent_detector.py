# llm/intent_detector.py

"""
Intent detector for Text-to-SQL.

WHY THIS FILE IS USED:
- Before generating SQL, we identify what the user is asking.
- This helps with debugging, logging, prompt building, and SQL correction.

Example:
"Top 5 customers by spending"
Intent:
AGGREGATION + RANKING + JOIN
"""


class IntentDetector:
    """
    Simple rule-based intent detector.

    Later, this can also be replaced with Gemini/LLM-based intent detection.
    """

    def detect(self, question: str) -> dict:
        """
        Detects SQL-related intent from the user question.
        """

        q = question.lower()

        intents = []
        reasons = []

        if any(word in q for word in ["count", "how many", "total number"]):
            intents.append("COUNT")
            reasons.append("User is asking for number/count information.")

        if any(word in q for word in ["sum", "sales", "revenue", "spent", "amount"]):
            intents.append("AGGREGATION")
            reasons.append("User is asking for summed or calculated values.")

        if any(word in q for word in ["top", "highest", "most", "least", "lowest"]):
            intents.append("RANKING")
            reasons.append("User is asking for ordered/ranked results.")

        if any(word in q for word in ["by city", "by category", "group by", "per city", "per category"]):
            intents.append("GROUP_BY")
            reasons.append("User is asking for grouped results.")

        if any(word in q for word in ["where", "only", "completed", "pending", "cancelled"]):
            intents.append("FILTER")
            reasons.append("User is asking for filtered records.")

        if any(word in q for word in ["customer", "product", "order", "city", "category"]):
            intents.append("JOIN")
            reasons.append("Question likely needs multiple related tables.")

        if any(word in q for word in ["date", "month", "year", "day", "last", "today"]):
            intents.append("DATE_FILTER")
            reasons.append("User is asking about date-based filtering.")

        if not intents:
            intents.append("UNKNOWN")
            reasons.append("Could not confidently detect a specific SQL intent.")

        return {
            "intent": "_".join(intents),
            "intents": intents,
            "reason": " ".join(reasons)
        }


if __name__ == "__main__":
    detector = IntentDetector()

    question = "Show top 5 customers who spent the most money"

    result = detector.detect(question)

    print(result)