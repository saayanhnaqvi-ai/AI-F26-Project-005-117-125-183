"""Shared data contract. Every module imports column names from here.

amount sign convention: positive = money spent, negative = money received.
"""

COL_DATE = "date"
COL_DESC = "description"
COL_AMOUNT = "amount"
COL_CATEGORY = "category"
COL_SOURCE = "category_source"   # "rule", "fallback" or "none"
COL_UNUSUAL = "is_unusual"

UNCLEAR = "unclear"
CATEGORIES = ["food", "transport", "bills", "shopping", "entertainment", "health", UNCLEAR]