#route.py
from sql_detector import needs_sql

def detect_intent(text: str) -> str:
    t = text.strip().lower()

    # -------------------------------------------------
    # 1️⃣ COMMAND KEYWORDS (checked BEFORE LLM call)
    # -------------------------------------------------
    
    # UPDATE must be checked FIRST (before SHOW) because "my business" is substring of "update my business"
    update_keywords = ["update my business", "update my businesses", "update business", "update businesses", "edit business", "edit businesses", "modify business", "modify businesses", "2"]
    for kw in update_keywords:
        if kw in t or t == kw:
            return "UPDATE"
    
    # SHOW variations - check after UPDATE to avoid false matches
    show_keywords = ["show my business", "show my businesses", "show business", "show businesses", "view business", "see business", "1"]
    for kw in show_keywords:
        if kw in t or t == kw:
            return "SHOW"
    
    # Handle "my business" and "my businesses" separately (only if no update/edit/modify prefix)
    if t in ["my business", "my businesses"]:
        return "SHOW"
    
    # SKIP/BACK variations
    skip_keywords = ["skip", "back", "menu", "home", "0"]
    for kw in skip_keywords:
        if kw in t or t == kw:
            return "SKIP"

    # -------------------------------------------------
    # 2️⃣ SEARCH (DATABASE) - Only if not a command
    # -------------------------------------------------
    try:
        if needs_sql(text):
            return "SEARCH"
    except Exception:
        # If LLM fails, treat as general query
        pass

    # -------------------------------------------------
    # 3️⃣ GENERAL KNOWLEDGE (fallback)
    # -------------------------------------------------
    return "GENERAL"

