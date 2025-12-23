import streamlit as st
import sqlite3

from chat.state import init_state
from chat.router import detect_intent
from chat.login import login_ui
from chat.show import show_businesses
from chat.update import update_flow
from chat.ui import bot, user, next_prompt, business_card

from text_to_sql import generate_sql
from fast_result import fast_answer
from search_online import search_online_and_save


# -------------------------------------------------
# HELPER: CONTEXT-AWARE DISPLAY TEXT
# -------------------------------------------------

def get_display_text(raw_input: str) -> str:
    mode = st.session_state.mode

    # MAIN MENU
    if mode is None:
        return {
            "1": "Show my businesses",
            "2": "Update my business",
            "0": "Skip"
        }.get(raw_input, raw_input)

    # SUGGESTIONS MODE
    if mode == "suggestions" and raw_input.isdigit():
        if raw_input == "0":
            return "Back to Menu"

        idx = int(raw_input) - 1
        suggestions = st.session_state.pending_suggestions
        if 0 <= idx < len(suggestions):
            return suggestions[idx]["action"]

    # UPDATE MODE → keep raw input (field numbers or free text)
    return raw_input


# -------------------------------------------------
# INIT
# -------------------------------------------------

init_state()

st.set_page_config(
    page_title="CityHangAround",
    layout="wide"
)

st.title("🤖CityHangAround AI")


# -------------------------------------------------
# LOGIN
# -------------------------------------------------

if not st.session_state.authenticated:
    if login_ui():
        st.session_state.chat_history.append(
            bot(
                "✅ **Login successful!**\n\n"
                f"I found **{len(st.session_state.businesses)} business(es)** linked to your number.\n\n"
                + next_prompt()
            )
        )
        st.rerun()
    st.stop()


# -------------------------------------------------
# RENDER CHAT HISTORY
# -------------------------------------------------

for i, msg in enumerate(st.session_state.chat_history):
    is_last = (i == len(st.session_state.chat_history) - 1)
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"], unsafe_allow_html=True)

        if is_last and msg["role"] == "assistant":
            content = msg["content"]

            st.markdown("""
                <style>
                div.stButton > button {
                    border: none !important;
                    background: transparent !important;
                    color: #ffffff !important;
                    padding: 0 !important;
                    font-size: 16px !important;
                    font-weight: bold !important;
                    text-align: left !important;
                }
                div.stButton > button:hover {
                    color: #4a90e2 !important;
                    text-decoration: underline !important;
                }
                [data-testid="stHorizontalBlock"] {
                    gap: 0px !important;
                }
                [data-testid="column"] {
                    width: fit-content !important;
                    padding-right: 5px !important;
                }
                </style>
            """, unsafe_allow_html=True)

            if "What would you like to do next?" in content:
                cols = st.columns(4)
                if cols[0].button("1️⃣Show my businesses", key=f"lk_show_{i}"):
                    st.session_state.temp_input = "1"
                    st.rerun()
                if cols[1].button("2️⃣Update my business", key=f"lk_upd_{i}"):
                    st.session_state.temp_input = "2"
                    st.rerun()
                if cols[2].button("0️⃣Skip", key=f"lk_skip_{i}"):
                    st.session_state.temp_input = "0"
                    st.rerun()

            elif "Update Business Details" in content or "Update cancelled" in content:
                fields = [
                    ("1️⃣Name", "1"), ("2️⃣Address", "2"), ("3️⃣Phone", "3"),
                    ("4️⃣Website", "4"), ("5️⃣Category", "5"), ("6️⃣Area", "6"),
                    ("0️⃣Back", "0")
                ]
                cols = st.columns(len(fields))
                for idx, (label, val) in enumerate(fields):
                    if cols[idx].button(label, key=f"lk_field_{val}_{i}"):
                        st.session_state.temp_input = val
                        st.rerun()

            elif "Suggestions to improve your business" in content or "Remaining suggestions" in content:
                if st.session_state.pending_suggestions:
                    cols = st.columns(len(st.session_state.pending_suggestions) + 1)
                    for idx, sug in enumerate(st.session_state.pending_suggestions):
                        if cols[idx].button(sug["action"], key=f"lk_sug_{idx}_{i}"):
                            st.session_state.temp_input = str(idx + 1)
                            st.rerun()

                    if cols[-1].button("0️⃣Back to Menu", key=f"lk_sug_back_{i}"):
                        st.session_state.temp_input = "0"
                        st.rerun()

            elif "Please enter the new" in content:
                if st.button("⛔Cancel Update", key=f"lk_cancel_{i}"):
                    st.session_state.temp_input = "0"
                    st.rerun()


# -------------------------------------------------
# CHAT INPUT
# -------------------------------------------------

if st.session_state.temp_input:
    user_input = st.session_state.temp_input
    st.session_state.temp_input = None
else:
    user_input = st.chat_input("Type here...")

if not user_input:
    st.stop()

# ✅ CONTEXT-AWARE USER MESSAGE
display_text = get_display_text(user_input)
st.session_state.chat_history.append(user(display_text))


# -------------------------------------------------
# SUGGESTION FLOW (HIGHEST PRIORITY)
# -------------------------------------------------

if st.session_state.mode == "suggestions":
    idx = user_input.strip()

    if idx.isdigit():
        if idx == "0":
            st.session_state.mode = None
            st.session_state.chat_history.append(bot(next_prompt()))
            st.rerun()

        idx = int(idx) - 1
        suggestions = st.session_state.pending_suggestions

        if 0 <= idx < len(suggestions):
            field = suggestions[idx]["field"]

            if field in ["website", "category"]:
                st.session_state.mode = "update"
                st.session_state.update_field = field
                st.session_state.chat_history.append(
                    bot(
                        f"✏️ Please enter the new **{field}**\n\n"
                        "(Type **0** to cancel)"
                    )
                )
                st.rerun()

    st.session_state.chat_history.append(
        bot(
            "❌ **Invalid choice.**\n\n"
            "Please select one of the suggestions Below.\n"
            + next_prompt()
        )
    )
    st.rerun()


# -------------------------------------------------
# UPDATE FLOW
# -------------------------------------------------

if st.session_state.mode == "update":
    msg = update_flow(user_input)
    if msg:
        st.session_state.chat_history.append(msg)
    st.rerun()


# -------------------------------------------------
# INTENT DETECTION
# -------------------------------------------------

intent = detect_intent(user_input)


# -------------------------------------------------
# INTENT ROUTING
# -------------------------------------------------

if intent == "SHOW":
    show_businesses()

elif intent == "UPDATE":
    st.session_state.mode = "update"
    st.session_state.update_field = None
    st.session_state.chat_history.append(
        bot("🛠️ **Update Business Details**\n\n(Choose a field below to update)")
    )

elif intent == "SKIP":
    st.session_state.mode = None
    st.session_state.update_field = None
    st.session_state.chat_history.append(bot(next_prompt()))

elif intent == "SEARCH":
    try:
        sql = generate_sql(user_input)

        conn = sqlite3.connect("businesses.db")
        cur = conn.cursor()
        cur.execute(sql)

        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        conn.close()

        if not rows:
            online_results = search_online_and_save(user_input)
            if not online_results:
                st.session_state.chat_history.append(
                    bot("❌ No results found.\n\n" + next_prompt())
                )
            else:
                reply = "🌐 **Here’s what I found online:**\n\n"
                for r in online_results:
                    reply += business_card(r)
                reply += next_prompt()
                st.session_state.chat_history.append(bot(reply))
        else:
            reply = "## 🔍 Search Results\n\n"
            for r in rows:
                reply += business_card(dict(zip(cols, r)))
            reply += "\n---\n" + next_prompt()
            st.session_state.chat_history.append(bot(reply))

    except Exception as e:
        st.session_state.chat_history.append(bot(f"⚠️ Search failed: {e}"))

elif intent == "GENERAL":
    answer = fast_answer(user_input)
    st.session_state.chat_history.append(
        bot(answer + "\n\n" + next_prompt())
    )

else:
    st.session_state.chat_history.append(
        bot("🤔 I didn’t quite get that.\n\n" + next_prompt())
    )

st.rerun()
