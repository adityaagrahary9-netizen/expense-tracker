# Expense Tracker

Imports bank statement CSVs, categorizes spending, and shows where the money goes.

## Why I built this
<!-- WRITE THIS YOURSELF: 2-3 sentences. What annoyed you about tracking spending? -->

## Run it
```
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000 and import `sample_statement.csv` (or your own statement).

## How it works
- Flask + SQLite, no ORM, so the SQL is visible.
- CSV columns differ between banks, so the importer finds columns by name (date, narration/description, debit/amount).
- Categories come from keyword rules in `CATEGORY_RULES`. Wrong guesses can be fixed from the table.
- Re-importing the same file doesn't create duplicates (UNIQUE constraint).

## Problems I ran into
<!-- WRITE THIS YOURSELF: real bugs, bank formats that broke the parser, what you changed. -->

## What I'd improve next
<!-- WRITE THIS YOURSELF -->
