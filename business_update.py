# business_update.py

import sqlite3
import pandas as pd
import os

CSV_FILE = "google_maps_listings.csv"

ALLOWED_FIELDS = [
    "name",
    "address",
    "phone_number",
    "website",
    "category",
    "subcategory",
    "area",
    "city",
    "state"
]

def update_business(business_id: int, updates: dict):
    updates = {k: v for k, v in updates.items() if k in ALLOWED_FIELDS}

    if not updates:
        return False

    fields = []
    values = []

    for k, v in updates.items():
        fields.append(f"{k} = ?")
        values.append(v)

    values.append(business_id)

    query = f"""
        UPDATE google_maps_listings
        SET {', '.join(fields)}
        WHERE id = ?
    """

    # Update SQLite database
    conn = sqlite3.connect("businesses.db")
    cursor = conn.cursor()
    cursor.execute(query, values)
    conn.commit()
    conn.close()

    # Also update CSV file if it exists
    try:
        if os.path.exists(CSV_FILE):
            df = pd.read_csv(CSV_FILE)
            
            # Find row with matching id
            if 'id' in df.columns:
                mask = df['id'] == business_id
                if mask.any():
                    for field, value in updates.items():
                        if field in df.columns:
                            df.loc[mask, field] = value
                    
                    df.to_csv(CSV_FILE, index=False)
                    print(f"✅ CSV updated for business ID {business_id}")
    except Exception as e:
        print(f"⚠️ CSV update failed: {e}")
        # Don't fail the whole update if CSV sync fails

    return True
