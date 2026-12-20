"""Finance analyst agent: load a statement, categorise it, flag unusual spending, write a report."""
import sys
from pathlib import Path

from agent.analyzer import flag_unusual
from agent.categorizer import categorize
from agent.loader import StatementError, load_statement
from agent.report import write_report

DEFAULT_STATEMENT = "data/sample_statement.csv"


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_STATEMENT
    try:
        df, info = load_statement(path)
    except StatementError as err:
        print(f"Error: {err}")
        return 1

    df = flag_unusual(categorize(df))
    report_path = write_report(df, info, Path(path).name)

    print(f"Read {info['rows_read']} rows, kept {info['rows_kept']} spending rows.")
    print(f"Categories with no rule match: {int((df['category'] == 'unclear').sum())} rows.")
    print(f"Unusual transactions flagged: {int(df['is_unusual'].sum())}.")
    print(f"Report written to {report_path}")
    return 0

if __name__ == "__main__":
    sys.exit(main())