# Expense Tracker

Imports bank statement CSVs, categorizes spending, and shows where the money goes.

## Why I built this
I never knew where my money was going each month. My bank statement is just a long list of transactions, so I wanted a simple tool that sorts them into categories and shows charts. I also wanted to practice building a full project with Python, Flask and SQLite.

## Run it
```
pip install -r requirements.txt
python app.py
```
Then open http://127.0.0.1:5000 and import `sample_statement.csv` (or your own statement).

## How it works
1. **Import:** I upload a bank statement CSV. The app finds the date, description and amount columns by their names, because every bank names them differently.
2. **Clean:** Dates in different formats (like 02-11-2026 or 2026-11-02) are converted to one format. Only money going out is saved as an expense. Salary and other credits are skipped.
3. **Categorize:** Each transaction is matched against keyword rules (for example "swiggy" becomes Food, "uber" becomes Travel). Anything unknown goes to "Other". I can change a wrong category from a dropdown in the table.
4. **Store:** Data is saved in a SQLite database using plain SQL. A UNIQUE rule on date, description and amount stops the same transaction from being added twice if I import a file again.
5. **Show:** The dashboard shows total spending, a chart by category, a chart by month, and a month filter. Charts are drawn with Chart.js.

**Tech used:** Python, Flask, SQLite, HTML/CSS, Chart.js

## What I'd improve next
- Monthly budget limit, with a warning when spending crosses it
- Search and filter transactions by name, category or date
- Fix the duplicate check so two identical purchases on the same day are both saved
- Support more banks' CSV formats
- Export the data back to CSV
