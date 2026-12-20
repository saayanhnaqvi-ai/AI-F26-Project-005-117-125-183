"""Generate a fake bank statement for the Finance Analyst Agent.

Run from the project root:   python data/make_sample.py
Output:                      data/sample_statement.csv

Everything here is made up. Amounts are in PKR.
Sign convention: positive = money spent, negative = money received.
"""
import calendar
import csv
import random
from datetime import date
from pathlib import Path

random.seed(42)  # same output on every machine

MONTHS = [(2026, 8), (2026, 9), (2026, 10), (2026, 11)]

# category -> (merchant descriptions, (min amount, max amount), transactions per month)
SPENDING = {
    "food": (
        ["FOODPANDA ORDER", "KFC RESTAURANT", "HABIB BAKERY", "CHAI POINT CAFE", "BURGER SHACK"],
        (400, 2500),
        14,
    ),
    "transport": (
        ["CAREEM RIDE", "INDRIVE TRIP", "PSO FUEL STATION", "SHELL PETROL PUMP"],
        (300, 3000),
        8,
    ),
    "shopping": (
        ["DARAZ PK ORDER", "KHAADI STORE", "SAPPHIRE OUTLET"],
        (2000, 12000),
        3,
    ),
    "entertainment": (
        ["CINEPAX TICKETS", "NETFLIX SUBSCRIPTION"],
        (800, 2500),
        2,
    ),
    "health": (
        ["PHARMACY MEDICINE", "CITY CLINIC FEE"],
        (500, 4000),
        2,
    ),
}

# (description, (min amount, max amount), times per month)
BILLS = [
    ("ELECTRICITY BILL GEPCO", (6000, 14000), 1),
    ("SNGPL GAS BILL", (1500, 5000), 1),
    ("PTCL INTERNET BILL", (3500, 3500), 1),
    ("JAZZ MOBILE LOAD", (300, 1000), 2),
]

# Merchants that no keyword rule should match: they test the "unclear" path
UNCLEAR_MERCHANTS = [
    "MUHAMMAD ALI TRADERS",
    "XYZ ENTERPRISES",
    "POS TERMINAL 4471",
    "RAFIQ AND SONS",
]

# Deliberately inflated purchases the agent should flag as unusual
ANOMALIES = [
    (date(2026, 9, 14), "FOODPANDA ORDER", 14800.00),
    (date(2026, 10, 9), "CAREEM RIDE", 9500.00),
    (date(2026, 11, 21), "DARAZ PK ORDER", 85000.00),
]


def random_date(year, month):
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, random.randint(1, last_day))


def build_rows():
    rows = []
    for year, month in MONTHS:
        # Money received (negative amount): the loader must not count this as spending
        rows.append((date(year, month, 1), "SALARY CREDIT", -85000.00))

        for merchants, (low, high), per_month in SPENDING.values():
            for _ in range(per_month):
                rows.append((
                    random_date(year, month),
                    random.choice(merchants),
                    round(random.uniform(low, high), 2),
                ))

        for description, (low, high), per_month in BILLS:
            for _ in range(per_month):
                rows.append((
                    random_date(year, month),
                    description,
                    round(random.uniform(low, high), 2),
                ))

        for _ in range(3):
            rows.append((
                random_date(year, month),
                random.choice(UNCLEAR_MERCHANTS),
                round(random.uniform(500, 6000), 2),
            ))

    rows.extend(ANOMALIES)
    rows.sort(key=lambda r: (r[0], r[1]))
    return rows


def main():
    out_path = Path(__file__).parent / "sample_statement.csv"
    rows = build_rows()
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "description", "amount"])
        for d, description, amount in rows:
            writer.writerow([d.isoformat(), description, f"{amount:.2f}"])
    print(f"Wrote {len(rows)} rows to {out_path}")


if __name__ == "__main__":
    main()