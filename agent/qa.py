"""Answer spending questions. Every number is computed with pandas, never guessed."""
import re

from agent.analyzer import monthly_totals
from agent.schema import CATEGORIES, COL_AMOUNT, COL_CATEGORY, COL_DATE, COL_DESC, COL_UNUSUAL

MONTH_NAMES = {
    "january": 1, "jan": 1, "february": 2, "feb": 2, "march": 3, "mar": 3,
    "april": 4, "apr": 4, "may": 5, "june": 6, "jun": 6, "july": 7, "jul": 7,
    "august": 8, "aug": 8, "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10, "november": 11, "nov": 11, "december": 12, "dec": 12,
}

# Words that carry no filtering meaning. Anything else the parser cannot place is
# reported back to the user instead of being silently ignored.
STOPWORDS = {
    "a", "about", "all", "am", "and", "any", "are", "as", "at", "be", "by", "can", "cost",
    "count", "did", "do", "does", "during", "each", "expense", "expenses", "for", "from",
    "give", "had", "has", "have", "how", "i", "in", "is", "it", "last", "list", "many", "me",
    "merchant", "merchants", "money", "month", "months", "much", "my", "number", "of", "on",
    "or", "overall", "paid", "pay", "per", "please", "purchase", "purchases", "show", "spend",
    "spending", "spent", "tell", "the", "this", "to", "total", "transaction", "transactions",
    "was", "were", "what", "where", "which", "who", "with", "you", "your",
    "top", "biggest", "largest", "most", "unusual", "flagged", "suspicious", "odd",
    "outlier", "outliers", "anomaly", "anomalies", "anomalous",
}

HELP_TEXT = """I can answer questions like:
  how much did I spend on food?
  how much on transport in october?
  food and bills in 2026-09
  how much did I spend on foodpanda?
  how many transactions in november?
  top 3 merchants
  show unusual spending"""


def _money(value):
    return f"{value:,.2f}"


def _month_of(df):
    return df[COL_DATE].dt.to_period("M").astype(str)


# ---- fixed menu answers -------------------------------------------------

def category_summary(df):
    totals = df.groupby(COL_CATEGORY)[COL_AMOUNT].agg(["count", "sum"]).sort_values("sum", ascending=False)
    lines = [f"{'Category':<16}{'Count':>7}{'Total':>14}"]
    for category, row in totals.iterrows():
        lines.append(f"{category:<16}{int(row['count']):>7}{_money(row['sum']):>14}")
    lines.append(f"{'TOTAL':<16}{len(df):>7}{_money(df[COL_AMOUNT].sum()):>14}")
    return "\n".join(lines)


def monthly_summary(df):
    return monthly_totals(df).to_string(float_format=lambda v: f"{v:,.2f}")


def top_merchants(df, n=5):
    totals = df.groupby(COL_DESC)[COL_AMOUNT].agg(["count", "sum"]).sort_values("sum", ascending=False).head(n)
    lines = [f"{'Merchant':<28}{'Count':>7}{'Total':>14}"]
    for merchant, row in totals.iterrows():
        lines.append(f"{merchant:<28}{int(row['count']):>7}{_money(row['sum']):>14}")
    return "\n".join(lines)


def unusual_list(df):
    flagged = df[df[COL_UNUSUAL]]
    if flagged.empty:
        return "No unusual transactions found."
    lines = [f"{len(flagged)} unusual transaction(s):"]
    for _, row in flagged.iterrows():
        lines.append(
            f"  {row[COL_DATE]:%Y-%m-%d}  {row[COL_DESC]:<24}{_money(row[COL_AMOUNT]):>12}  ({row[COL_CATEGORY]})"
        )
    return "\n".join(lines)


# ---- typed questions ----------------------------------------------------

def answer_question(df, question):
    """Turn a typed question into a pandas filter and return the answer as text."""
    text = question.lower().strip()
    if not text:
        return HELP_TEXT

    months_in_data = sorted(_month_of(df).unique())

    # 1) Month filter: "october", "oct" or "2026-10"
    periods, missing = set(), []
    for ym in re.findall(r"\b\d{4}-\d{2}\b", text):
        if ym in months_in_data:
            periods.add(ym)
        else:
            missing.append(ym)
    for name, number in MONTH_NAMES.items():
        if re.search(rf"\b{name}\b", text):
            hits = [m for m in months_in_data if int(m[5:]) == number]
            if hits:
                periods.update(hits)
            else:
                missing.append(name)
    if missing:
        return (f"No data for {', '.join(missing)}. "
                f"This statement covers {months_in_data[0]} to {months_in_data[-1]}.")

    # 2) Category filter (one or more category names)
    words = re.findall(r"[a-z]+", text)
    categories = [c for c in CATEGORIES if c in words]

    # 3) Merchant filter: words that appear in some transaction description
    vocab = {w for d in df[COL_DESC].unique() for w in re.findall(r"[a-z]+", d)}
    known = STOPWORDS | set(CATEGORIES) | set(MONTH_NAMES)
    merchant_words = [w for w in words if w in vocab and w not in known]
    leftover = [w for w in words if w not in vocab and w not in known]

    has_filter = bool(categories or merchant_words or periods)
    if leftover and not has_filter:
        return (f"I could not match '{' '.join(leftover)}' to a category, month or merchant.\n"
                + HELP_TEXT)

    # Apply the filters
    sub = df
    parts = []
    if periods:
        sub = sub[_month_of(sub).isin(periods)]
        parts.append("in " + ", ".join(sorted(periods)))
    if categories:
        sub = sub[sub[COL_CATEGORY].isin(categories)]
        parts.insert(0, "on " + ", ".join(categories))
    for word in merchant_words:
        sub = sub[sub[COL_DESC].str.contains(rf"\b{re.escape(word)}\b", regex=True)]
    if merchant_words:
        parts.insert(0, "matching '" + " ".join(merchant_words) + "'")
    where = " ".join(parts) if parts else "in total"
    note = f"\n(Ignored: {', '.join(leftover)})" if leftover else ""

    if sub.empty:
        return f"No transactions found {where}.{note}"

    # 4) What does the person want to know?
    if re.search(r"\b(unusual|flagged|suspicious|odd|outliers?|anomal\w*)\b", text):
        return unusual_list(sub) + note
    top = re.search(r"\btop(?:\s+(\d+))?\b|\b(biggest|largest|most)\b", text)
    if top:
        n = min(int(top.group(1)), 20) if top.group(1) else 5
        return top_merchants(sub, n) + note
    if re.search(r"\b(how many|count|number of)\b", text):
        return f"{len(sub)} transactions {where}.{note}"
    if has_filter or re.search(r"\b(how much|spend|spent|total)\b", text):
        return f"You spent {_money(sub[COL_AMOUNT].sum())} {where} ({len(sub)} transactions).{note}"
    return HELP_TEXT