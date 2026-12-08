# Project Title
Finance analyst agent
## Team

| Name        | Roll Number        | GitHub                        |
| ----------- | ------------------ | ----------------------------- |
| [Ammar Farooq] | [24014119-005] | [https://github.com/ammarsohi61-sys] |
| [Aayan Haider] | [24014119-117] | [https://github.com/saayanhnaqvi-ai] |
| [Haseeb Amjad] | [24014119-125] | [https://github.com/Master-O2] |
| [Jahanzib Iqram] |[24014119-183] | [https://github.com/jahanzaibiqram454-spec] |

## Idea

**One sentence:** Our agent reads exported bank or wallet statements (CSV), sorts every transaction into a spending category, flags unusual spending, and answers questions such as "how much did I spend on food?".

## Agent Design

**What it perceives (input):** A CSV statement file (date, description, amount) and typed questions from the user in a terminal menu. For the public repository we use made-up sample data only, never real statements.

**How it decides:** 
Categorising: keyword rules map each transaction description to a category (food, transport, bills, shopping, etc.). Transactions that match no rule are marked "unclear" and sent to a fallback step (an LLM through OpenRouter, or a simple scoring method) for a best guess.

Spotting unusual spending: for each category we compute the mean and standard deviation with Pandas/NumPy and flag any transaction more than 2 standard deviations above the mean, or any category total well above its usual monthly level.

Answering questions: the user's question is matched to a query (by category, month or merchant) and computed with Pandas, so numbers come from the data and are not invented.

**What it does (output / action):** Writes a monthly summary report (Markdown file) with totals per category, a list of unusual transactions and warnings, and prints answers to the user's questions in the terminal.

### Diagram

flowchart TD
    A[Start: user selects CSV statement] --> B[Load and clean data with Pandas]
    B --> C{Category rule matches description?}
    C -- Yes --> D[Assign category]
    C -- No --> E[Fallback: LLM or scoring guesses category]
    E --> D
    D --> F[Compute totals per category and month]
    F --> G{Amount far above category average?}
    G -- Yes --> H[Flag transaction as unusual]
    G -- No --> I[Mark as normal]
    H --> J[Write monthly summary report]
    I --> J
    J --> K{User asks a question?}
    K -- Yes --> L[Query data and print answer]
    L --> K
    K -- No --> M[End]

## Tools and Libraries

| Need              | What we will use                        |
| ----------------- | --------------------------------------- |
| [Getting data]    | [e.g. requests, BeautifulSoup]          |
| [Processing]      | [e.g. Pandas, NumPy]                    |
| [Decision making] | [e.g. rules, a local model, OpenRouter] |
| [Output]          | [e.g. terminal, a file, Pygame window]  |

**How to run it:** [The exact commands someone would type after cloning, for example `pip install -r requirements.txt` then `python main.py`.]

## Constraints Check

- [ ] Runs from a Python script on a local computer
- [ ] Does not use n8n, Zapier, GitHub Actions or a hosting service
- [ ] Setup steps will be in the README and `requirements.txt` is included
- [ ] No API keys are committed (`.env` is in `.gitignore`, `.env.example` is included)
- [ ] Can be shown working in about five minutes

## Plan

| Milestone | Goal                                              | Owner    |
| --------- | ------------------------------------------------- | -------- |
| 1         | [Smallest version that runs end to end]           | [Name]   |
| 2         | [Main feature]                                    | [Name]   |
| 3         | [Second feature or polish]                        | [Name]   |
| 4         | [README, testing on a fresh clone, demo practice] | Everyone |

## Risks

| What could go wrong                     | What we will do about it                      |
| --------------------------------------- | --------------------------------------------- |
| [e.g. the website changes or blocks us] | [e.g. save sample pages locally to demo from] |
| [e.g. we run out of time]               | [e.g. we will cut feature X first]            |
