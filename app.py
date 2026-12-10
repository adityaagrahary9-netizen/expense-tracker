import csv
import io
import json
import sqlite3
from datetime import datetime

from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "change-this-before-deploying"
DB_PATH = "expenses.db"

# Keyword -> category. Extend this with the merchants YOU actually spend on.
CATEGORY_RULES = {
    "Food": ["swiggy", "zomato", "restaurant", "cafe", "dominos", "mcdonald", "kfc","chai"],
    "Travel": ["uber", "ola", "irctc", "redbus", "metro", "petrol", "fuel"],
    "Shopping": ["amazon", "flipkart", "myntra", "ajio"],
    "Bills": ["airtel", "jio", "electricity", "recharge", "broadband", "rent"],
    "Entertainment": ["netflix", "spotify", "hotstar", "bookmyshow"],
    "Education": ["udemy", "coursera", "tuition", "stationery"],
}
CATEGORIES = list(CATEGORY_RULES) + ["Other"]

DATE_FORMATS = ["%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d", "%d %b %Y", "%d-%b-%Y", "%d/%m/%y"]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                description TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                UNIQUE(date, description, amount)
            )"""
        )


def categorize(description):
    text = description.lower()
    for category, keywords in CATEGORY_RULES.items():
        if any(k in text for k in keywords):
            return category
    return "Other"


def parse_date(raw):
    raw = raw.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(raw, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"Unrecognised date: {raw!r}")


def parse_amount(raw):
    raw = (raw or "").strip().replace(",", "").replace("₹", "").replace("$", "")
    if not raw:
        return 0.0
    negative = raw.startswith("(") or raw.startswith("-")
    value = float(raw.strip("()-"))
    return -value if negative else value


def find_column(headers, *candidates):
    for h in headers:
        if any(c in h.lower() for c in candidates):
            return h
    return None


def import_csv(text):
    """Return (added, skipped). Only money going OUT is stored as an expense."""
    reader = csv.DictReader(io.StringIO(text))
    headers = reader.fieldnames or []
    date_col = find_column(headers, "date")
    desc_col = find_column(headers, "description", "narration", "details", "particulars")
    debit_col = find_column(headers, "debit", "withdrawal")
    amount_col = find_column(headers, "amount")
    if not (date_col and desc_col and (debit_col or amount_col)):
        raise ValueError("Could not find date, description and amount columns.")

    added = skipped = 0
    with get_db() as conn:
        for row in reader:
            try:
                if debit_col:
                    spent = parse_amount(row[debit_col])
                else:
                    value = parse_amount(row[amount_col])
                    spent = -value if value < 0 else 0.0
                if spent <= 0:
                    skipped += 1
                    continue
                desc = row[desc_col].strip()
                cur = conn.execute(
                    "INSERT OR IGNORE INTO transactions (date, description, amount, category) VALUES (?,?,?,?)",
                    (parse_date(row[date_col]), desc, spent, categorize(desc)),
                )
                added += cur.rowcount
                skipped += 1 - cur.rowcount
            except (ValueError, KeyError):
                skipped += 1
    return added, skipped


@app.route("/")
def index():
    month = request.args.get("month", "")
    with get_db() as conn:
        months = [r[0] for r in conn.execute(
            "SELECT DISTINCT substr(date,1,7) FROM transactions ORDER BY 1 DESC")]
        where, params = ("WHERE substr(date,1,7)=?", (month,)) if month else ("", ())
        rows = conn.execute(
            f"SELECT * FROM transactions {where} ORDER BY date DESC", params).fetchall()
        by_cat = conn.execute(
            f"SELECT category, SUM(amount) total FROM transactions {where} GROUP BY category ORDER BY total DESC",
            params).fetchall()
        by_month = conn.execute(
            "SELECT substr(date,1,7) m, SUM(amount) total FROM transactions GROUP BY m ORDER BY m").fetchall()
    total = sum(r["amount"] for r in rows)
    return render_template(
        "index.html", rows=rows, total=total, months=months, month=month,
        categories=CATEGORIES,
        cat_data=json.dumps({r["category"]: r["total"] for r in by_cat}),
        month_data=json.dumps({r["m"]: r["total"] for r in by_month}),
    )


@app.post("/upload")
def upload():
    file = request.files.get("file")
    if not file or not file.filename.lower().endswith(".csv"):
        flash("Please choose a .csv file.")
        return redirect(url_for("index"))
    try:
        added, skipped = import_csv(file.read().decode("utf-8-sig"))
        flash(f"Imported {added} expenses ({skipped} rows skipped).")
    except (ValueError, UnicodeDecodeError) as e:
        flash(f"Import failed: {e}")
    return redirect(url_for("index"))


@app.post("/recategorize/<int:tx_id>")
def recategorize(tx_id):
    category = request.form.get("category")
    if category in CATEGORIES:
        with get_db() as conn:
            conn.execute("UPDATE transactions SET category=? WHERE id=?", (category, tx_id))
    return redirect(request.referrer or url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
