"""Write the spending summary as a Markdown file."""
from pathlib import Path

from agent.analyzer import (
    MIN_GROUP_SIZE,
    SKIP_CATEGORIES,
    THRESHOLD,
    category_baselines,
    monthly_totals,
)
from agent.schema import COL_AMOUNT, COL_CATEGORY, COL_DATE, COL_DESC, COL_SOURCE, COL_UNUSUAL, UNCLEAR


def _money(value):
    return f"{value:,.2f}"


def _table(headers, rows):
    """Build a Markdown table. '|' inside a cell would break it, so escape it."""
    def cell(value):
        return str(value).replace("|", "\\|")

    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(cell(c) for c in row) + " |")
    return "\n".join(lines)


def build_report(df, info, source_name):
    """Return the report as a Markdown string. df must already be categorised and flagged."""
    total = df[COL_AMOUNT].sum()
    first, last = df[COL_DATE].min(), df[COL_DATE].max()
    unclear = df[df[COL_CATEGORY] == UNCLEAR]

    out = ["# Spending report", ""]
    out.append(f"Source file: `{source_name}`  ")
    out.append(f"Period: {first:%Y-%m-%d} to {last:%Y-%m-%d}  ")
    out.append(f"Total spending: {_money(total)} (amounts in the statement's currency)")
    out.append("")

    out += ["## Data checked", ""]
    out.append(_table(["Check", "Count"], [
        ["Rows read", info["rows_read"]],
        ["Rows dropped (unreadable)", info["bad_rows_dropped"]],
        ["Rows dropped (credits or zero amount)", info["credits_dropped"]],
        ["Spending rows analysed", info["rows_kept"]],
        ["Rows no category rule matched", len(df[df[COL_SOURCE] != "rule"])],
    ]))
    out.append("")

    out += ["## Spending by category", ""]
    by_cat = df.groupby(COL_CATEGORY)[COL_AMOUNT].agg(["count", "sum"])
    by_cat = by_cat.sort_values("sum", ascending=False)
    out.append(_table(["Category", "Transactions", "Total", "Share"], [
        [cat, int(row["count"]), _money(row["sum"]), f"{row['sum'] / total * 100:.1f}%"]
        for cat, row in by_cat.iterrows()
    ]))
    out.append("")

    out += ["## Spending by month", ""]
    monthly = monthly_totals(df)
    categories = list(monthly.columns)
    out.append(_table(["Month"] + categories + ["Total"], [
        [month] + [_money(monthly.loc[month, c]) for c in categories] + [_money(monthly.loc[month].sum())]
        for month in monthly.index
    ]))
    out.append("")

    out += ["## Unusual transactions", ""]
    flagged = df[df[COL_UNUSUAL]]
    if flagged.empty:
        out.append("No unusual transactions found.")
    else:
        baselines = category_baselines(df)
        rows = []
        for _, row in flagged.iterrows():
            base = baselines.loc[row[COL_CATEGORY]]
            rows.append([
                f"{row[COL_DATE]:%Y-%m-%d}",
                row[COL_DESC],
                _money(row[COL_AMOUNT]),
                row[COL_CATEGORY],
                _money(base["median"]),
                f"{row[COL_AMOUNT] / base['median']:.1f}x",
            ])
        out.append(_table(["Date", "Description", "Amount", "Category", "Typical (median)", "Times typical"], rows))
    out.append("")

    out += ["## Transactions without a category", ""]
    if unclear.empty:
        out.append("Every transaction matched a category rule.")
    else:
        grouped = unclear.groupby(COL_DESC)[COL_AMOUNT].agg(["count", "sum"])
        grouped = grouped.sort_values("sum", ascending=False)
        out.append(_table(["Description", "Transactions", "Total"], [
            [desc, int(row["count"]), _money(row["sum"])] for desc, row in grouped.iterrows()
        ]))
    out.append("")

    guessed = df[df[COL_SOURCE] == "fallback"]
    if not guessed.empty:
        out += ["## Categories guessed by the AI fallback", ""]
        out.append("These are model guesses, not rule matches. Check them before relying on them.")
        out.append("")
        grouped = guessed.groupby([COL_DESC, COL_CATEGORY])[COL_AMOUNT].agg(["count", "sum"])
        grouped = grouped.sort_values("sum", ascending=False)
        out.append(_table(["Description", "Guessed category", "Transactions", "Total"], [
            [desc, cat, int(row["count"]), _money(row["sum"])]
            for (desc, cat), row in grouped.iterrows()
        ]))
        out.append("")

    skipped = ", ".join(sorted(SKIP_CATEGORIES))
    out += ["## How unusual spending is decided", ""]
    out.append(
        f"A transaction is flagged when it is more than {THRESHOLD} robust standard deviations "
        f"above the median of its category (the spread is estimated with the median absolute "
        f"deviation). Categories with fewer than {MIN_GROUP_SIZE} transactions, and the "
        f"categories {skipped}, are not checked."
    )
    out.append("")
    return "\n".join(out)


def write_report(df, info, source_name, out_path="reports/summary.md"):
    """Write the report to out_path (folders are created if needed) and return the path."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(build_report(df, info, source_name), encoding="utf-8")
    return out_path