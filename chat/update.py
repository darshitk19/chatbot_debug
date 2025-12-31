#updates.py
import streamlit as st
from business_update import update_business
from business_by_phone import get_businesses_by_phone
from chat.ui import business_card, next_prompt, bot
from chat.suggestions import analyze_business

FIELDS = {
    "1": "name",
    "2": "address",
    "3": "phone_number",
    "4": "website",
    "5": "category",
    "6": "area",
}

def update_flow(user_input):
    val = user_input.strip()
    val_lower = val.lower()

    # Create mapping for text inputs (case-insensitive)
    FIELD_MAP = {
        # Number keys
        "1": "name", "2": "address", "3": "phone_number", 
        "4": "website", "5": "category", "6": "area",
        "7": "city", "8": "state",
        
        # Full field names
        "name": "name", "address": "address", "phone_number": "phone_number",
        "website": "website", "category": "category", "area": "area",
        "city": "city", "state": "state",
        
        # Common aliases
        "phone": "phone_number", "mobile": "phone_number", "number": "phone_number", "contact": "phone_number",
        "addr": "address", "location": "address",
        "web": "website", "site": "website", "url": "website",
        "cat": "category", "type": "category",
        "locality": "area", "neighborhood": "area", "place": "area",
        "city": "city", "state": "state",
        
        # Back/Cancel commands
        "0": "__back__", "back": "__back__", "menu": "__back__", "home": "__back__",
    }

    # STEP 1: Select field (if no field selected yet)
    if not st.session_state.update_field:
        # Check for back/cancel
        if val_lower in ["0", "back", "menu", "home"]:
            st.session_state.mode = None
            st.session_state.pending_suggestions = []
            return bot(next_prompt())

        field = FIELD_MAP.get(val_lower)

        if not field or field == "__back__":
            # Check if user typed a search query instead of a field
            words = val.split()
            search_keywords = ["best", "top", "find", "search", "near", "in", "stores", "shops", "restaurant", "hotel"]
            is_search_query = len(words) >= 3 or any(kw in val_lower for kw in search_keywords)
            
            if is_search_query:
                return bot(
                    f"🔍 It looks like you want to search for **\"{val}\"**\n\n"
                    "👉 Type **0** or click **Back** to go back and search.\n\n"
                    "---\n\n"
                    "Or choose a field below to update:"
                )
            
            return bot(
                "❌ **Please choose a field to update:**\n\n"
                # Links will be rendered here
            )

        st.session_state.update_field = field
        return bot(
            f"✏️ Please enter the new **{field.replace('_', ' ')}**\n\n"
            "(Type **0** to cancel)"
        )

    # STEP 2: Save value (field already selected)
    if val_lower in ["0", "cancel", "back", "menu"]:
        # Capture the field before resetting
        cancelled_field = st.session_state.update_field
        field_display = cancelled_field.replace('_', ' ') if cancelled_field else "field"
        
        st.session_state.update_field = None
        return bot(f"📍 **Update cancelled ({field_display}).** What field would you like to update?")

    # 🛑 PROTECTION: Check if user by mistake typed a command instead of a value
    command_keywords = ["show", "update", "edit", "view", "my business", "my businesses", "search", "find"]
    is_accidental_command = any(ck in val_lower for ck in command_keywords) and len(user_input.split()) <= 3
    
    if is_accidental_command:
        return bot(
            f"⚠️ **Sorry, I didn't get that.**\n\n"
            f"You are currently updating the **{st.session_state.update_field.replace('_', ' ')}**.\n\n"
            f"Please **write the proper new value** or type **0** to cancel."
        )
    
    # Actually update the business
    update_business(
        st.session_state.businesses[0]["id"],
        {st.session_state.update_field: user_input}
    )

    # Refresh data
    st.session_state.businesses = get_businesses_by_phone(
        st.session_state.phone
    )
    business = st.session_state.businesses[0]

    # Reset state
    st.session_state.update_field = None
    st.session_state.mode = None

    # STEP 3: Respond with updated business
    reply = "✅ **Update successful!**\n\n"
    reply += "## 🪪 Updated Business Details\n\n"
    reply += business_card(business)

    # STEP 4: Re-analyze suggestions
    suggestions = analyze_business(business)
    if suggestions:
        reply += "\n**⚠️ Remaining suggestions**\n\n"
        
        editable_sugs = [s for s in suggestions if s['field'] != "reviews"]
        info_sugs = [s for s in suggestions if s['field'] == "reviews"]

        for i, sug in enumerate(editable_sugs):
            reply += f"{i+1}. **{sug['title']}**\n{sug['reason']}\n👉 Type **{i+1}** to {sug['action']}\n\n"
        
        for sug in info_sugs:
            reply += f"ℹ️ **{sug['title']}**\n{sug['reason']}\n\n"
        
        reply += "\n0️⃣ Back to Menu"

        st.session_state.pending_suggestions = editable_sugs
        st.session_state.mode = "suggestions"
    else:
        reply += "\n" + next_prompt()

    return bot(reply)

