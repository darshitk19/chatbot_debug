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
# 🔹 MINIMAL ADDITION: UPDATE FIELD LABELS
# -------------------------------------------------

UPDATE_FIELD_LABELS = {
    "1": "Name",
    "2": "Address",
    "3": "Phone",
    "4": "Website",
    "5": "Category",
    "6": "Area",
    "0": "Back to Menu"
}

UPDATE_FIELD_REVERSE = {v.lower(): v for v in UPDATE_FIELD_LABELS.values()}


# -------------------------------------------------
# HELPER: CONTEXT-AWARE DISPLAY TEXT
# -------------------------------------------------

def get_display_text(raw_input: str) -> str:
    mode = st.session_state.mode
    key = raw_input.strip().lower()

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

    # ✅ UPDATE MODE (MINIMAL FIX)
    if mode == "update":
        # 👇 NEW: explicit cancel handling
        if raw_input == "__cancel__":
            return "Cancel Update"

        if key in UPDATE_FIELD_LABELS:
            return UPDATE_FIELD_LABELS[key]

        if key in UPDATE_FIELD_REVERSE:
            return UPDATE_FIELD_REVERSE[key]

        return raw_input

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
# RENDER CHAT HISTORY (UNCHANGED)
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

            elif "Update Business Details" in content or "Update cancelled" in content or "choose a field below to update" in content:
                # Show suggestion buttons if there are suggestions (Filter out reviews)
                sugs_to_show = [s for s in st.session_state.pending_suggestions if s['field'] != "reviews"]
                if sugs_to_show and "Suggestions to improve" in content:
                    st.markdown("**Quick fix suggestions:**")
                    field_to_num = {
                        "name": "1", "address": "2", "phone_number": "3",
                        "website": "4", "category": "5", "area": "6",
                        "city": "7", "state": "8"
                    }
                    sug_cols = st.columns(min(len(sugs_to_show) + 1, 6))
                    for idx, sug in enumerate(sugs_to_show):
                        if sug_cols[idx].button(sug["action"], key=f"lk_sug_{idx}_{i}"):
                            # Use field number instead of sequence index
                            st.session_state.temp_input = field_to_num.get(sug["field"], str(idx + 1))
                            st.rerun()
                    st.markdown("---")
                
                # Always show field buttons
                fields = [
                    ("1️⃣ Name", "1"), ("2️⃣ Address", "2"), ("3️⃣ Phone", "3"),
                    ("4️⃣ Website", "4"), ("5️⃣ Category", "5"), ("6️⃣ Area", "6"),
                    ("0️⃣ Back to Menu", "0")
                ]
                cols = st.columns(len(fields))
                for idx, (label, val) in enumerate(fields):
                    if cols[idx].button(label, key=f"lk_field_{val}_{i}"):
                        st.session_state.temp_input = val
                        st.rerun()

            elif "Suggestions to improve your business" in content or "Remaining suggestions" in content:
                # Filter editable sugs from state
                sugs = st.session_state.pending_suggestions if st.session_state.pending_suggestions else []
                sugs_to_show = [s for s in sugs if s.get('field') != "reviews"]
                
                # Show buttons
                cols = st.columns(max(len(sugs_to_show) + 1, 1))
                for idx, sug in enumerate(sugs_to_show):
                    if cols[idx].button(sug["action"], key=f"lk_sug_{idx}_{i}"):
                        st.session_state.temp_input = str(idx + 1)
                        st.rerun()

                # Always show back button if this message is showing
                if cols[-1].button("0️⃣ Back to Menu", key=f"lk_sug_back_{i}"):
                    st.session_state.temp_input = "0"
                    st.rerun()

            elif "Please enter the new" in content:
                # 👇 ONLY CHANGE HERE
                if st.button("⛔Cancel Update", key=f"lk_cancel_{i}"):
                    st.session_state.temp_input = "__cancel__"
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

display_text = get_display_text(user_input)
st.session_state.chat_history.append(user(display_text))


# -------------------------------------------------
# UPDATE FLOW
# -------------------------------------------------

# 👇 map cancel token to original cancel logic
if user_input == "__cancel__":
    user_input = "0"

if st.session_state.mode == "update":
    msg = update_flow(user_input)
    if msg:
        st.session_state.chat_history.append(msg)
    st.rerun()


# -------------------------------------------------
# SUGGESTION MODE HANDLER
# -------------------------------------------------

if st.session_state.mode == "suggestions":
    sugs = st.session_state.pending_suggestions
    input_lower = user_input.strip().lower()
    
    # 🔙 Back to menu
    if input_lower in ["0", "back", "menu", "skip", "home"]:
        st.session_state.mode = None
        st.session_state.pending_suggestions = []
        st.session_state.chat_history.append(bot(next_prompt()))
        st.rerun()
    
    selected = None
    
    # Check for digit input (1, 2, 3, etc.)
    if user_input.isdigit():
        idx = int(user_input) - 1
        if 0 <= idx < len(sugs):
            selected = sugs[idx]
    
    # Check for text input matching suggestion fields
    if not selected:
        # Keywords for each field
        field_keywords = {
            "website": ["website", "add website", "web", "site"],
            "category": ["category", "add category", "cat"],
            "area": ["area", "add area", "neighborhood", "locality"],
            "city": ["city", "add city"],
            "state": ["state", "add state", "province"],
            "reviews": ["reviews", "review", "get reviews", "more reviews"]
        }
        
        # Find matching suggestion
        for sug in sugs:
            field = sug.get("field", "")
            keywords = field_keywords.get(field, [field])
            for kw in keywords:
                if kw in input_lower or input_lower == kw:
                    selected = sug
                    break
            if selected:
                break
    
    # ✅ Process selected suggestion
    if selected:
        st.session_state.mode = "update"
        st.session_state.update_field = selected["field"]
        
        st.session_state.chat_history.append(
            bot(f"✏️ Please enter the new **{selected['field']}**\n\n(Type **0** to cancel)")
        )
        st.rerun()

    # If no match found, let it fall through to intent detection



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
    from chat.suggestions import analyze_business
    
    business = st.session_state.businesses[0]
    suggestions = analyze_business(business)
    
    st.session_state.mode = "update"
    st.session_state.update_field = None
    
    # Mapping for suggestions to match button numbers
    field_to_num = {
        "name": "1", "address": "2", "phone_number": "3",
        "website": "4", "category": "5", "area": "6",
        "city": "7", "state": "8"
    }
    
    # Build reply with business card
    reply = "🛠️ **Update Business Details**\n\n"
    reply += business_card(business)
    
    # Show suggestions if any
    if suggestions:
        reply += "\n⚠️ **Suggestions to improve your business:**\n\n"
        for sug in suggestions:
            num = field_to_num.get(sug['field'], "?")
            reply += f"• **{sug['title']}**: {sug['reason']}\n"
            
            # Only add action prompt for editable fields (those in field_to_num)
            if sug['field'] != "reviews":
                if num != "?":
                    reply += f"   👉 Type **{num}** or click **{sug['action']}**\n\n"
                else:
                    reply += f"   👉 Click **{sug['action']}** to fix this\n\n"
            else:
                reply += "\n" # Spacing for informational reviews suggestion
        
        st.session_state.pending_suggestions = suggestions
    
    reply += "\n(Choose a field below to update)"
    st.session_state.chat_history.append(bot(reply))

elif intent == "SKIP":
    st.session_state.mode = None
    st.session_state.update_field = None
    st.session_state.chat_history.append(bot(next_prompt()))

elif intent == "SEARCH":
    db_results = []
    
    # STEP 1: Try simple keyword search FIRST (no LLM needed)
    try:
        from simple_search import simple_db_search
        db_results = simple_db_search(user_input, limit=5)
    except Exception as e:
        print(f"Simple search failed: {e}")
    
    # STEP 2: If simple search found nothing, try LLM-based SQL
    if not db_results:
        try:
            sql = generate_sql(user_input)
            conn = sqlite3.connect("businesses.db")
            cur = conn.cursor()
            cur.execute(sql)
            rows = cur.fetchall()
            cols = [c[0] for c in cur.description]
            conn.close()
            db_results = [dict(zip(cols, r)) for r in rows]
        except Exception as db_err:
            print(f"LLM SQL search failed: {db_err}")
    
    # STEP 3: Display results
    if db_results:
        reply = "## 🔍 Search Results\n\n"
        for r in db_results:
            reply += business_card(r)
        reply += "\n" + next_prompt()
        st.session_state.chat_history.append(bot(reply))
    else:
        st.session_state.chat_history.append(
            bot("❌ No results found for your search.\n\n" + next_prompt())
        )

elif intent == "GENERAL":
    # 🛑 Check for broken/typo commands first (e.g. single word 'show' or 'update')
    t = user_input.lower().strip()
    # List of keywords that are "incomplete" on their own
    broken_cmds = [
        "sho ", "sho", "show", 
        "updat", "update", 
        "edi ", "edi", "edit", 
        "modi", "modify",
        "sear", "search", 
        "fnd ", "find", 
        "view", "see"
    ]
    
    # If it's a single word from the list or a very short input
    is_incomplete = t in broken_cmds or (any(bc in t for bc in broken_cmds) and len(t) < 12)
    
    if is_incomplete:
        answer = "⚠️ **Sorry, I didn't quite get that.** Please **write a proper command** like 'Show my business', 'Update my business', or search for a service."
    else:
        answer = fast_answer(user_input)
        
    st.session_state.chat_history.append(
        bot(answer + "\n\n" + next_prompt())
    )

else:
    st.session_state.chat_history.append(
        bot("⚠️ **Sorry, I didn't quite get that.** Please **write a proper command** or search for a service.\n\n" + next_prompt())
    )

st.rerun()
