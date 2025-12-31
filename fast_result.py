import json
import joblib
import numpy as np
import os
from sklearn.metrics.pairwise import cosine_similarity
import sqlite3

# ✅ ADD THIS (important)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TFIDF_FILE = os.path.join(BASE_DIR, "tfidf_index.joblib")
MISSED_FAQ_FILE = os.path.join(BASE_DIR, "missed_faq.json")

SIMILARITY_THRESHOLD = 0.35

DEFAULT_ANSWER = "⚠️ **Sorry, I didn't understand that.** Please **write a proper question** or choose an option from the menu below."

# ✅ SAFE LOAD
if not os.path.exists(TFIDF_FILE):
    raise FileNotFoundError(
        f"TF-IDF index not found at {TFIDF_FILE}. "
        "Run the TF-IDF training script first."
    )

tfidf_data = joblib.load(TFIDF_FILE)
def save_missed_query(user_query: str):
    if os.path.exists(MISSED_FAQ_FILE):
        with open(MISSED_FAQ_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {"faqs": []}

    data["faqs"].append({
        "id": "missed_question",
        "patterns": [user_query],
        "tags": ["unanswered"],
        "answer": ""
    })

    with open(MISSED_FAQ_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def search_tfidf(user_query: str):
    vectorizer = tfidf_data["vectorizer"]
    tfidf_matrix = tfidf_data["tfidf_matrix"]
    answers = tfidf_data["answers"]

    query_vec = vectorizer.transform([user_query])
    similarities = cosine_similarity(query_vec, tfidf_matrix)[0]

    best_idx = np.argmax(similarities)
    best_score = similarities[best_idx]

    if best_score < SIMILARITY_THRESHOLD:
        return None

    return answers[best_idx]


def fast_answer(user_query: str) -> str:
    result = search_tfidf(user_query)

    if result:
        return result

    save_missed_query(user_query)
    return DEFAULT_ANSWER


if __name__ == "__main__":
    while True:
        q = input("\nAsk something: ").strip()
        if q.lower() == "exit":
            break
        print("ANSWER:", fast_answer(q))
