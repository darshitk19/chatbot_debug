# fast_result.py

import joblib
import numpy as np
import os
from sklearn.metrics.pairwise import cosine_similarity
from openpyxl import Workbook, load_workbook
from llm_client import call_llm
from models import MODEL


SYSTEM_PROMPT = """
You are a helpful, concise assistant.

Rules:
- Answer clearly and directly
- Keep responses short unless explanation is required
- Do NOT mention databases or SQL
- Do NOT hallucinate unknown facts
"""

EXCEL_FILE = "online_answers.xlsx"
SIMILARITY_THRESHOLD = 0.3

tfidf_data = joblib.load("tfidf_index.joblib")

def save_online_answer(question, answer):
    if not os.path.exists(EXCEL_FILE):
        wb = Workbook()
        ws = wb.active
        ws.append(["Question", "Answer", "Source"])
    else:
        wb = load_workbook(EXCEL_FILE)
        ws = wb.active

    ws.append([question, answer, "LLM"])
    wb.save(EXCEL_FILE)


def search_tfidf(user_query):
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
    # 1. Try FAQ via TF-IDF
    result = search_tfidf(user_query)

    if result:
        return result

    # 2. Fallback to LLM (online)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_query}
    ]

    response = call_llm(
        messages=messages,
        model=MODEL
    )

    answer = response.get("content", "").strip()

    if not answer:
        return "Sorry, I couldn't find an answer."

    # 3. Store ONLINE answer in Excel
    save_online_answer(user_query, answer)

    return answer


if __name__ == "__main__":
    while True:
        q = input("\nAsk something: ").strip()
        if q.lower() == "exit":
            break
        print("ANSWER:", fast_answer(q))
