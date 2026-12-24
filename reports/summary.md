# Spending report

Source file: `demo_bank_statement.csv`  
Period: 2026-01-01 to 2026-06-30  
Total spending: 604,795.30 (amounts in the statement's currency)

## Data checked

| Check | Count |
| --- | --- |
| Rows read | 133 |
| Rows dropped (unreadable) | 2 |
| Rows dropped (credits or zero amount) | 8 |
| Spending rows analysed | 123 |
| Rows no category rule matched | 33 |

## Spending by category

| Category | Transactions | Total | Share |
| --- | --- | --- | --- |
| shopping | 20 | 206,360.56 | 34.1% |
| health | 18 | 174,614.68 | 28.9% |
| bills | 19 | 81,833.95 | 13.5% |
| unclear | 20 | 70,291.63 | 11.6% |
| transport | 11 | 27,169.71 | 4.5% |
| food | 17 | 25,282.27 | 4.2% |
| entertainment | 18 | 19,242.50 | 3.2% |

## Spending by month

| Month | bills | entertainment | food | health | shopping | transport | unclear | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-01 | 21,252.69 | 3,785.95 | 0.00 | 33,225.58 | 12,139.15 | 3,587.91 | 8,316.76 | 82,308.04 |
| 2026-02 | 3,789.53 | 3,601.36 | 1,050.43 | 9,580.49 | 104,331.53 | 0.00 | 9,377.11 | 131,730.45 |
| 2026-03 | 3,189.83 | 1,771.38 | 12,393.04 | 4,231.60 | 18,999.69 | 8,114.68 | 8,359.85 | 57,060.07 |
| 2026-04 | 20,228.82 | 2,717.54 | 5,305.71 | 118,937.70 | 11,281.92 | 2,742.23 | 7,963.62 | 169,177.54 |
| 2026-05 | 21,781.17 | 2,820.44 | 3,340.09 | 8,134.15 | 8,252.23 | 5,638.40 | 6,645.53 | 56,612.01 |
| 2026-06 | 11,591.91 | 4,545.83 | 3,193.00 | 505.16 | 51,356.04 | 7,086.49 | 29,628.76 | 107,907.19 |

## Unusual transactions

| Date | Description | Amount | Category | Typical (median) | Times typical |
| --- | --- | --- | --- | --- | --- |
| 2026-02-14 | electronics mega store | 68,500.00 | shopping | 5,219.66 | 13.1x |
| 2026-04-09 | hospital surgery payment | 92,000.00 | health | 4,297.12 | 21.4x |
| 2026-05-13 | pso fuel station | 5,638.40 | transport | 1,584.12 | 3.6x |
| 2026-06-09 | shell petrol pump | 5,602.34 | transport | 1,584.12 | 3.5x |
| 2026-06-18 | luxury watch store | 47,500.00 | shopping | 5,219.66 | 9.1x |

## Transactions without a category

| Description | Transactions | Total |
| --- | --- | --- |
| muhammad ali traders | 4 | 22,466.73 |
| alpha services | 6 | 19,120.15 |
| rafiq and sons | 6 | 19,073.43 |
| xyz enterprises | 3 | 6,835.94 |
| pos terminal 4471 | 1 | 2,795.38 |

## Categories guessed by the AI fallback

These are model guesses, not rule matches. Check them before relying on them.

| Description | Guessed category | Transactions | Total |
| --- | --- | --- | --- |
| electronics mega store | shopping | 1 | 68,500.00 |
| luxury watch store | shopping | 1 | 47,500.00 |
| imtiaz supermarket | shopping | 5 | 23,146.93 |
| optician store | health | 4 | 13,154.84 |
| metro cash and carry | shopping | 2 | 9,252.14 |

## How unusual spending is decided

A transaction is flagged when it is more than 3.5 robust standard deviations above the median of its category (the spread is estimated with the median absolute deviation). Categories with fewer than 8 transactions, and the categories bills, unclear, are not checked.
