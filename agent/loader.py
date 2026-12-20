"""Load a bank statement CSV and turn it into a clean spending table."""
from pathlib import Path

import pandas as pd

from agent.schema import COL_AMOUNT, COL_DATE, COL_DESC

REQUIRED_COLUMNS = [COL_DATE, COL_DESC, COL_AMOUNT]


class StatementError(Exception):
    """Raised when the statement file cannot be used at all."""


def load_statement(path):
    """Read the CSV at `path` and return (spending_table, info).

    spending_table: DataFrame with columns date, description, amount,
        containing only money spent (amount > 0), sorted by date.
    info: dict with counts so the user can see what was dropped and why.
    """
    path = Path(path)
    if not path.exists():
        raise StatementError(f"File not found: {path}")

    try:
        df = pd.read_csv(path)
    except Exception as exc:
        raise StatementError(f"Could not read {path.name} as a CSV file: {exc}") from exc

    # Tolerate "Date", " amount " etc. in the header row
    df.columns = [str(c).strip().lower() for c in df.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise StatementError(
            f"Missing column(s): {', '.join(missing)}. "
            f"The file needs: {', '.join(REQUIRED_COLUMNS)}"
        )
    df = df[REQUIRED_COLUMNS].copy()
    rows_read = len(df)

    # Anything that cannot be parsed becomes NaT/NaN instead of crashing
    df[COL_DATE] = pd.to_datetime(df[COL_DATE], errors="coerce")
    df[COL_AMOUNT] = pd.to_numeric(df[COL_AMOUNT], errors="coerce")

    # 1) Drop unusable rows (bad date, bad amount, missing description)
    unusable = df[COL_DATE].isna() | df[COL_AMOUNT].isna() | df[COL_DESC].isna()
    bad_rows = int(unusable.sum())
    df = df[~unusable].copy()

    # 2) Clean descriptions so keyword rules can match them later
    df[COL_DESC] = (
        df[COL_DESC].astype(str).str.lower().str.replace(r"\s+", " ", regex=True).str.strip()
    )

    # 3) Keep spending only: credits (negative) and zero amounts are not spending
    not_spending = df[COL_AMOUNT] <= 0
    credits_dropped = int(not_spending.sum())
    df = df[~not_spending]

    df = df.sort_values(COL_DATE, kind="stable").reset_index(drop=True)

    info = {
        "rows_read": rows_read,
        "bad_rows_dropped": bad_rows,
        "credits_dropped": credits_dropped,
        "rows_kept": len(df),
    }
    if df.empty:
        raise StatementError("No spending rows left after cleaning the file.")
    return df, info