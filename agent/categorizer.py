"""Assign a spending category to each transaction using keyword rules."""
import re

from agent.schema import COL_CATEGORY, COL_DESC, COL_SOURCE, UNCLEAR

# Order matters: when a description matches several categories, the first one wins.
KEYWORD_RULES = {
    "bills": [
        "electricity", "gepco", "lesco", "sngpl", "gas bill", "water bill",
        "ptcl", "internet", "wifi", "mobile load", "jazz", "zong", "telenor", "ufone", "rent",
    ],
    "transport": [
        "careem", "indrive", "uber", "fuel", "petrol", "pso", "shell",
        "parking", "toll", "bus", "rickshaw",
    ],
    "food": [
        "foodpanda", "kfc", "mcdonalds", "burger", "pizza", "bakery", "cafe",
        "chai", "restaurant", "biryani", "bbq", "grocery",
    ],
    "health": [
        "pharmacy", "medicine", "clinic", "hospital", "doctor", "dental", "lab",
    ],
    "entertainment": [
        "cinepax", "cinema", "movie", "netflix", "spotify", "youtube", "steam",
    ],
    "shopping": [
        "daraz", "khaadi", "sapphire", "outlet", "mall", "clothing",
    ],
}

# \b = word boundary, so "bus" matches "bus fare" but not "business", and
# "jazz" matches "jazz mobile load" but not "jazzcash transfer".
_PATTERNS = {
    category: re.compile(r"\b(?:" + "|".join(re.escape(k) for k in keywords) + r")\b")
    for category, keywords in KEYWORD_RULES.items()
}


def categorize_description(description):
    """Return the category for one description, or UNCLEAR if no rule matches."""
    text = str(description).lower()
    for category, pattern in _PATTERNS.items():
        if pattern.search(text):
            return category
    return UNCLEAR


def categorize(df):
    """Return a copy of df with 'category' and 'category_source' columns added."""
    out = df.copy()
    out[COL_CATEGORY] = out[COL_DESC].map(categorize_description)
    out[COL_SOURCE] = out[COL_CATEGORY].map(lambda c: "none" if c == UNCLEAR else "rule")
    return out


def apply_fallback(df, mapping):
    """Apply suggested categories to rows still 'unclear'. Returns (new_df, rows_changed)."""
    out = df.copy()
    suggested = out[COL_DESC].map(mapping)
    use = (out[COL_CATEGORY] == UNCLEAR) & suggested.notna() & (suggested != UNCLEAR)
    out.loc[use, COL_CATEGORY] = suggested[use]
    out.loc[use, COL_SOURCE] = "fallback"
    return out, int(use.sum())