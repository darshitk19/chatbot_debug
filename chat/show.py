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
        reply += "\n ⚠️ Suggestions to improve your business \n\n"
        
        editable_sugs = [s for s in suggestions if s['field'] != "reviews"]
        info_sugs = [s for s in suggestions if s['field'] == "reviews"]

        for i, sug in enumerate(editable_sugs):
            reply += f"{i+1}. **{sug['title']}**\n{sug['reason']}\n👉 Type **{i+1}** to {sug['action']}\n\n"
        
        for sug in info_sugs:
            reply += f"ℹ️ **{sug['title']}**\n{sug['reason']}\n\n"
        
        reply += "\n0️⃣ Back to Menu"

        # 🔥 ENTER SUGGESTION MODE (Only editable ones get numbers)
        st.session_state.pending_suggestions = editable_sugs
        st.session_state.mode = "suggestions"

    else:
        # ✅ Only show menu if NO suggestions
        reply += "\n" + next_prompt()

    st.session_state.chat_history.append(bot(reply))
