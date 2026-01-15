from rag_engine import (
    answer_year_question,
    handle_after_year,
    handle_exact_year,
    extract_fact
)
from query_handler import parse_year_filter
from memory import Memory

memory = Memory()

print("🔒 PURE RAG SYSTEM STARTED (No Hallucination Mode)")

while True:
    query = input("\nAsk question (or type exit): ")
    if query.lower() == "exit":
        break

    # Memory check
    if "last question" in query.lower():
        last = memory.last()
        if last:
            print("\nAnswer:\n", last["q"])
        else:
            print("\nAnswer:\n ❌ No previous question.")
        continue

    # Year logic
    year_answer = answer_year_question(query)
    if year_answer:
        print("\nAnswer:\n", year_answer)
        memory.add(query, year_answer)
        continue

    year_filter = parse_year_filter(query)

    # After year
    if year_filter["type"] == "after":
        answer = handle_after_year(year_filter)
        print("\nAnswer:\n", answer)
        memory.add(query, answer)
        continue

    # Exact year document request
    if "give me" in query.lower() and year_filter["type"] == "exact":
        data = handle_exact_year(year_filter["year"])
        answer = data if data else "❌ Answer not available in documents."
        print("\nAnswer:\n", answer)
        memory.add(query, answer)
        continue

    # Fact extraction
    if year_filter["type"] == "exact":
        answer = extract_fact(query, year_filter["year"])
        print("\nAnswer:\n", answer)
        memory.add(query, answer)
        continue

    print("\nAnswer:\n ❌ Answer not available in documents.")
