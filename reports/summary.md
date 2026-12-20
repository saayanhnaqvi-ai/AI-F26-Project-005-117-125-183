# Spending report

Source file: `sample_statement.csv`  
Period: 2026-08-01 to 2026-11-30  
Total spending: 465,184.05 (amounts in the statement's currency)

## Data checked

| Check | Count |
| --- | --- |
| Rows read | 155 |
| Rows dropped (unreadable) | 0 |
| Rows dropped (credits or zero amount) | 4 |
| Spending rows analysed | 151 |
| Rows no category rule matched | 12 |

## Spending by category

| Category | Transactions | Total | Share |
| --- | --- | --- | --- |
| shopping | 13 | 165,988.58 | 35.7% |
| food | 57 | 89,577.28 | 19.3% |
| bills | 20 | 75,264.62 | 16.2% |
| transport | 33 | 66,219.99 | 14.2% |
| unclear | 12 | 38,561.34 | 8.3% |
| entertainment | 8 | 15,308.57 | 3.3% |
| health | 8 | 14,263.67 | 3.1% |

## Spending by month

| Month | bills | entertainment | food | health | shopping | transport | unclear | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-08 | 19,739.76 | 3,293.88 | 17,024.16 | 4,197.82 | 20,808.64 | 14,146.23 | 11,248.99 | 90,459.48 |
| 2026-09 | 16,984.38 | 3,556.78 | 38,913.31 | 2,606.81 | 13,166.56 | 11,979.03 | 6,842.64 | 94,049.51 |
| 2026-10 | 18,639.53 | 4,241.95 | 16,070.41 | 4,186.32 | 13,179.52 | 22,468.69 | 7,932.11 | 86,718.53 |
| 2026-11 | 19,900.95 | 4,215.96 | 17,569.40 | 3,272.72 | 118,833.86 | 17,626.04 | 12,537.60 | 193,956.53 |

## Unusual transactions

| Date | Description | Amount | Category | Typical (median) | Times typical |
| --- | --- | --- | --- | --- | --- |
| 2026-09-14 | foodpanda order | 14,800.00 | food | 1,330.57 | 11.1x |
| 2026-10-09 | careem ride | 9,500.00 | transport | 1,872.78 | 5.1x |
| 2026-11-21 | daraz pk order | 85,000.00 | shopping | 6,231.38 | 13.6x |

## Transactions without a category

| Description | Transactions | Total |
| --- | --- | --- |
| muhammad ali traders | 3 | 14,481.74 |
| rafiq and sons | 4 | 10,166.33 |
| xyz enterprises | 2 | 7,289.00 |
| pos terminal 4471 | 3 | 6,624.27 |

## How unusual spending is decided

A transaction is flagged when it is more than 3.5 robust standard deviations above the median of its category (the spread is estimated with the median absolute deviation). Categories with fewer than 8 transactions, and the categories bills, unclear, are not checked.
