#show.py
import streamlit as st
from chat.ui import business_card, next_prompt, bot
from chat.suggestions import analyze_business

def show_businesses():
    business = st.session_state.businesses[0]

    reply = "## 🪪 Your Business\n\n"
    reply += business_card(business)

    suggestions = analyze_business(business)

    if suggestions:
        reply += "\n---\n### ⚠️ Suggestions to improve your business\n\n"
        
        for i, sug in enumerate(suggestions):
            reply += f"{i+1}. {sug['title']}\n\n{sug['reason']}\n\n👉 Type {i+1} to {sug['action']}\n\n"
        
        reply += "0️⃣ Back to Menu"

        # 🔥 ENTER SUGGESTION MODE
        st.session_state.pending_suggestions = suggestions
        st.session_state.mode = "suggestions"

    else:
        # ✅ Only show menu if NO suggestions
        reply += "\n---\n" + next_prompt()

    st.session_state.chat_history.append(bot(reply))
