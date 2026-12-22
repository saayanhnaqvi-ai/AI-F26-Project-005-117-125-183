"""Finance analyst agent: load a statement, categorise it, flag unusual spending, write a report."""
import sys
from pathlib import Path

from agent import llm, qa
from agent.analyzer import flag_unusual
from agent.categorizer import apply_fallback, categorize
from agent.loader import StatementError, load_statement
from agent.report import write_report
from agent.schema import COL_CATEGORY, COL_DESC, UNCLEAR

DEFAULT_STATEMENT = "data/sample_statement.csv"

MENU = """
What would you like to see?
  1. Spending by category
  2. Spending by month
  3. Top merchants
  4. Unusual transactions
  5. Ask a question
  6. Use AI to categorise the unclear rows (optional)
  7. Quit"""


def use_ai_fallback(df, info, source_name):
    """Ask the AI to guess categories for unclear rows. Returns the (possibly updated) table."""
    unclear = df.loc[df[COL_CATEGORY] == UNCLEAR, COL_DESC].unique().tolist()
    if not unclear:
        print("Nothing to do: every transaction already has a category.")
        return df
    try:
        settings = llm.get_settings()
    except llm.LLMError as err:
        print(f"AI fallback is {err}")
        return df

    print(f"This sends {len(unclear)} merchant names (no amounts, no dates) to {llm.destination_text(settings)}.")
    try:
        answer = input("Continue? (y/n): ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        print()
        return df
    if answer != "y":
        print("Cancelled.")
        return df

    try:
        mapping = llm.suggest_categories(unclear)
    except llm.LLMError as err:
        print(f"AI fallback skipped: {err}")
        return df

    new_df, changed = apply_fallback(df, mapping)
    new_df = flag_unusual(new_df)  # categories changed, so the baselines changed too
    write_report(new_df, info, source_name)
    for description, category in mapping.items():
        print(f"  {description:<28} -> {category}")
    print(f"{changed} rows recategorised. These are AI guesses. Report updated.")
    return new_df


def run_menu(df, info, source_name):
    while True:
        print(MENU)
        try:
            choice = input("Choose 1-7: ").strip()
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
            df = use_ai_fallback(df, info, source_name)
        elif choice == "7":
            return
        else:
            print("Please enter a number from 1 to 7.")


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_STATEMENT
    try:
        df, info = load_statement(path)
    except StatementError as err:
        print(f"Error: {err}")
        return 1

    source_name = Path(path).name
    df = flag_unusual(categorize(df))
    report_path = write_report(df, info, source_name)

    print(f"Read {info['rows_read']} rows, kept {info['rows_kept']} spending rows.")
    print(f"Categories with no rule match: {int((df['category'] == 'unclear').sum())} rows.")
    print(f"Unusual transactions flagged: {int(df['is_unusual'].sum())}.")
    print(f"Report written to {report_path}")

    run_menu(df, info, source_name)
    return 0


if __name__ == "__main__":
    sys.exit(main())