#ui.py
import streamlit as st

def business_card(b):
    def clean_v(v):
        if v is None: return "none"
        s = str(v).strip()
        if s.lower() in ["none", "n/a", "null", ""]: return "none"
        return s

    name = clean_v(b.get('name'))
    category = clean_v(b.get('category') or b.get('subcategory')).upper()
    address = clean_v(b.get('address'))
    phone = clean_v(b.get('phone_number'))
    avg_rating = clean_v(b.get('reviews_average'))
    rev_count = clean_v(b.get('reviews_count'))
    website = clean_v(b.get('website'))
    
    area = clean_v(b.get('area'))
    city = clean_v(b.get('city'))
    state = clean_v(b.get('state'))

    # Location Footer (Always shown, parts show 'none' if missing)
    loc_items = [
        f"🏘️ {area}",
        f"🏙️ {city}",
        f"🏛️ {state}"
    ]
    footer_row = f'<div style="margin: 2px 0 12px 30px; font-size: 0.85rem; color: #94a3b8; display: flex; gap: 10px; flex-wrap: wrap;">{" <span style=\'color:#475569;\'>&bull;</span> ".join(loc_items)}</div>'

    web_html = f'🌐 <a href="{website}" target="_blank" style="color:#60a5fa;text-decoration:none;">{website}</a>' if website != "none" else '🌐 <span style="color:#475569;font-style:italic;">none</span>'

    card_html = (
        f'<div style="background:#0b1220;border:1px solid #1e293b;border-radius:14px;padding:20px;margin-bottom:20px;color:#f1f5f9;font-family:system-ui,-apple-system,sans-serif;line-height:1.5;">'
        f'<div style="font-size:1.3rem;font-weight:700;color:#ffffff;margin-bottom:4px;">🏢 {name}</div>'
        f'<div style="font-size:0.85rem;font-weight:800;color:#38bdf8;margin-bottom:16px;letter-spacing:1px;">📂 {category}</div>'
        f'<div style="margin-bottom:2px;display:flex;gap:10px;"><span>📍</span><span>{address}</span></div>'
        f'{footer_row}'
        f'<div style="margin-bottom:8px;display:flex;gap:10px;"><span>📞</span><span style="font-weight:600;">{phone}</span></div>'
        f'<div style="margin-bottom:8px;display:flex;gap:10px;"><span>⭐</span><span><b>{avg_rating}</b> <span style="color:#94a3b8;font-size:0.85rem;">({rev_count} reviews)</span></span></div>'
        f'<div style="margin-bottom:4px;display:flex;gap:10px;">{web_html}</div>'
        f'</div>'
    )
    return card_html

def next_prompt():
    return (
        "### 🤖 What would you like to do next?\n\n"
        # Links will be rendered here via app.py
        "\n💡 *You can also just type anything to search*\n"
        "_Example: best biryani in chirala_"
    )


def bot(msg):
    return {"role": "assistant", "content": msg}

def user(msg):
    return {"role": "user", "content": msg}
