import pickle
import faiss
import re

INDEX_PATH = "faiss_store/index.faiss"
META_PATH = "faiss_store/metadata.pkl"

index = faiss.read_index(INDEX_PATH)

with open(META_PATH, "rb") as f:
    metadata = pickle.load(f)

# ---------------- YEAR LOGIC ----------------
def answer_year_question(query):
    q = query.lower()

    rules = {
        "ai-based customer support chatbot": "ai-based customer support chatbot",
        "remote work policy": "remote work policy",
        "cloud services": "cloud services"
    }

    if "which year" in q:
        for key, phrase in rules.items():
            if key in q:
                for meta in metadata:
                    if phrase in meta["content"].lower():
                        return f"{meta['year']} (Source: {meta['source']})"
        return "❌ Answer not available in documents."

    return None

# ---------------- AFTER YEAR ----------------
def handle_after_year(year_filter):
    results = []

    for meta in metadata:
        if meta["year"] > year_filter["year"]:
            results.append(
                f"Year {meta['year']} ({meta['source']}):\n{meta['content']}"
            )

    if not results:
        return "❌ Answer not available in documents."

    return "\n\n".join(results)

# ---------------- EXACT YEAR FILE ----------------
def handle_exact_year(year):
    results = []
    for meta in metadata:
        if meta["year"] == year:
            results.append(meta["content"])

    return "\n".join(results) if results else None

# ---------------- FACT EXTRACTION ----------------
def extract_fact(query, year):
    text = ""
    source = ""

    for meta in metadata:
        if meta["year"] == year:
            text = meta["content"]
            source = meta["source"]
            break

    if not text:
        return "❌ Answer not available in documents."

    patterns = {
        "net profit": r"Net Profit:\s*([0-9.,]+\s*(Million USD|USD))",
        "total revenue": r"Total Revenue:\s*([0-9.,]+\s*(Million USD|USD))",
        "total expenses": r"Total Expenses:\s*([0-9.,]+\s*(Million USD|USD))",
        "employee": r"Employee Count:\s*(\d+)",
        "customer satisfaction": r"Customer Satisfaction Score:\s*(\d+%)"
    }

    for key, pattern in patterns.items():
        if key in query.lower():
            match = re.search(pattern, text)
            if match:
                return f"{match.group(0)} (Source: {source})"

    return "❌ Answer not available in documents."
