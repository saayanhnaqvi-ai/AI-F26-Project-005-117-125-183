"""Find unusual transactions and compute monthly totals."""
import pandas as pd

from agent.schema import COL_AMOUNT, COL_CATEGORY, COL_DATE, COL_UNUSUAL, UNCLEAR

MIN_GROUP_SIZE = 8     # categories with fewer transactions are not checked
# Not checked: "bills" mixes very different payees (electricity vs mobile load) and
# "unclear" is an unknown mixture, so one typical amount per category means nothing.
SKIP_CATEGORIES = {"bills", UNCLEAR}
THRESHOLD = 3.5        # flag amounts this many "robust deviations" above the median
MAD_TO_SIGMA = 1.4826  # makes MAD comparable to a standard deviation (normal data)
MEANAD_TO_SIGMA = 1.2533  # same idea for mean absolute deviation (fallback)


def _median_and_scale(amounts):
    """Return (typical amount, typical spread) using the median, not the mean."""
    median = amounts.median()
    deviation = (amounts - median).abs()
    mad = deviation.median()
    if mad > 0:
        return median, MAD_TO_SIGMA * mad
    # More than half the amounts are identical, so MAD is 0: use mean deviation instead
    mean_ad = deviation.mean()
    if mean_ad > 0:
        return median, MEANAD_TO_SIGMA * mean_ad
    return median, 0.0  # every amount identical: nothing can be unusual


def category_baselines(df):
    """Per category: count, typical (median) amount, and the amount above which we flag."""
    rows = []
    for category, group in df.groupby(COL_CATEGORY):
        median, scale = _median_and_scale(group[COL_AMOUNT])
        checked = category not in SKIP_CATEGORIES and len(group) >= MIN_GROUP_SIZE
        if checked and scale > 0:
            flag_above = median + THRESHOLD * scale
        else:
            flag_above = float("nan")  # skipped category or too few transactions
        rows.append({
            COL_CATEGORY: category,
            "count": len(group),
            "median": round(median, 2),
            "flag_above": round(flag_above, 2),
        })
    return pd.DataFrame(rows).set_index(COL_CATEGORY)


def flag_unusual(df):
    """Return a copy of df with a boolean 'is_unusual' column."""
    baselines = category_baselines(df)
    limits = df[COL_CATEGORY].map(baselines["flag_above"])
    out = df.copy()
    out[COL_UNUSUAL] = out[COL_AMOUNT] > limits  # a missing limit (NaN) gives False
    return out


def monthly_totals(df):
    """Total spending per month (rows) and category (columns)."""
    month = df[COL_DATE].dt.to_period("M").astype(str)
    table = df.groupby([month, df[COL_CATEGORY]])[COL_AMOUNT].sum().unstack(fill_value=0.0)
    return table.rename_axis("month").round(2)