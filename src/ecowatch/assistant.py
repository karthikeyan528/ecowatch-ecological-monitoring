
from ollama import chat

from ecowatch.tools import (
    get_total_trees,
    get_health_distribution,
    get_poor_health_trees,
)

MODEL = "llama3.2:1b"


def retrieve_evidence(question):
    q = question.lower()

    # Identify questions about poor-health trees first.
    if "poor" in q or "unhealthy" in q:
        result = get_poor_health_trees()
        return "Poor-health observations", result

    if any(word in q for word in [
        "distribution", "health status", "healthy", "moderate",
        "health condition", "tree health"
    ]):
        result = get_health_distribution()
        return "Tree health distribution", result

    if any(word in q for word in [
        "how many trees", "total trees", "number of trees",
        "trees recorded", "tree count", "count of trees"
    ]):
        result = get_total_trees()
        return "Total recorded trees", result

    return None, None


def ask_ecowatch(question):
    topic, evidence = retrieve_evidence(question)

    if topic is None:
        return (
            "I can currently answer questions about total recorded "
            "trees, tree health distribution and poor-health trees."
        )

    messages = [
        {
            "role": "system",
            "content": (
                "You are EcoWatch, an ecological monitoring assistant. "
                "Explain the supplied database evidence clearly. "
                "Never contradict, change or invent the supplied values. "
                "If a list is empty, explicitly say no matching records "
                "were found. Only describe recorded observations."
            )
        },
        {
            "role": "user",
            "content": (
                f"Question: {question}\n"
                f"Database query: {topic}\n"
                f"Actual database result: {evidence}\n\n"
                "Answer using only this database result."
            )
        }
    ]

    response = chat(
        model=MODEL,
        messages=messages,
        options={"temperature": 0}
    )

    return response.message.content

