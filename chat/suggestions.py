#suggestions.py
def analyze_business(business: dict):
    """
    Returns a list of improvement suggestions
    """
    suggestions = []

    def is_missing(val):
        if not val: return True
        return str(val).strip().lower() in ["none", "n/a", "null", ""]

    # Name missing
    if is_missing(business.get("name")):
        suggestions.append({
            "field": "name",
            "title": "Business name is missing",
            "reason": "A clear business name helps customers identify and remember you.",
            "action": "🏢Add business name"
        })

    # Address missing
    if is_missing(business.get("address")):
        suggestions.append({
            "field": "address",
            "title": "Address is missing",
            "reason": "Complete address helps customers find your physical location easily.",
            "action": "📍Add address"
        })

    # Phone missing
    if is_missing(business.get("phone_number")):
        suggestions.append({
            "field": "phone_number",
            "title": "Phone number is missing",
            "reason": "Customers need a way to contact you directly.",
            "action": "📞Add phone number"
        })

    # Website missing
    if is_missing(business.get("website")):
        suggestions.append({
            "field": "website",
            "title": "Website is missing",
            "reason": (
                "A website increases customer trust and helps your business "
                "rank higher on Google search."
            ),
            "action": "🌐Add website now"
        })

    # Category missing
    if is_missing(business.get("category")):
        suggestions.append({
            "field": "category",
            "title": "Category is missing",
            "reason": (
                "Category helps customers find you when they search "
                "for services near them."
            ),
            "action": "👉Add category"
        })

    # Area missing
    if is_missing(business.get("area")):
        suggestions.append({
            "field": "area",
            "title": "Area is missing",
            "reason": "Specific area info helps local customers find your exact neighborhood.",
            "action": "🏘️Add area"
        })

    # City missing
    if is_missing(business.get("city")):
        suggestions.append({
            "field": "city",
            "title": "City is missing",
            "reason": "Adding your city ensures you appear in city-wide searches.",
            "action": "🏙️Add city"
        })

    # State missing
    if is_missing(business.get("state")):
        suggestions.append({
            "field": "state",
            "title": "State is missing",
            "reason": "State information is required for proper regional indexing.",
            "action": "🏛️Add state"
        })

    # Low reviews
    if business.get("reviews_count", 0) < 5:
        suggestions.append({
            "field": "reviews",
            "title": "Boost your reviews",
            "reason": (
                "\n1. Ask happy customers for a review after a purchase.\n"
                "2. Share a direct review link via WhatsApp or SMS.\n"
                "3. Offer great service to naturally encourage feedback.\n"
                "4. Reply to existing reviews to show you care."
            ),
            "action": "📈 Improve visibility"
        })

    return suggestions
