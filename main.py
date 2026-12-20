"""Finance analyst agent: load a statement, categorise it, flag unusual spending, write a report."""
import sys
from pathlib import Path

from agent import qa
from agent.analyzer import flag_unusual
from agent.categorizer import categorize
from agent.loader import StatementError, load_statement
from agent.report import write_report

DEFAULT_STATEMENT = "data/sample_statement.csv"

MENU = """
What would you like to see?
  1. Spending by category
  2. Spending by month
  3. Top merchants
  4. Unusual transactions
  5. Ask a question
  6. Quit"""


def run_menu(df):
    while True:
        print(MENU)
        try:
            choice = input("Choose 1-6: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        print()
        if choice == "1":
            print(qa.category_summary(df))
        elif choice == "2":
            print(qa.monthly_summary(df))
        elif choice == "3":
            print(qa.top_merchants(df))
        elif choice == "4":
            print(qa.unusual_list(df))
        elif choice == "5":
            try:
                question = input("Your question: ")
            except (EOFError, KeyboardInterrupt):
                print()
                return
            print()
            print(qa.answer_question(df, question))
        elif choice == "6":
            return
        else:
            print("Please enter a number from 1 to 6.")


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

    run_menu(df)
    return 0


if __name__ == "__main__":
    sys.exit(main())