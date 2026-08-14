# Fraud Watch — AI-Powered Transaction Monitoring

A small internship project that watches over bank and NBFC customer transactions, spots behaviour that looks off, and raises alerts before the money keeps moving.

It works in two halves:

- A **rule engine** that runs three pre-trained machine-learning models against incoming transactions and flags suspicious ones.
- A **Django web app** where you log in, pull in transaction data, switch the engine on and off, build your own monitoring rules, and see the alerts show up as charts and reports.

Built for the 2026 internship program at Kognitive Emerging Software Services LLP.

---

## What's inside

| Piece | What it does |
| --- | --- |
| `model/` | The machine-learning side — training scripts, CSV datasets, and the three saved `.pickle` models. |
| `session_1/` | The Django app — login, dashboard, rule editor, config toggles, and the reports page. |
| `soumadip_db_dump.sql` | A MySQL dump of the working database, handy if you want a head start. |
| `requirements.txt` | Everything you need to `pip install` to get the web app running. |

### The three models

Each model looks for a different kind of suspicious pattern:

1. **GST Refund** — refunds that show up in a way they probably shouldn't.
2. **High Value Credit New Account** — big money landing in a brand-new account.
3. **New Account Followed By ATM Withdrawal** — an account that's opened and immediately drained at an ATM.

They're trained on the CSVs inside `model/` and saved as pickle files so the engine can just load and use them.

### The pages in the app

- **Dashboard** — bar and pie charts showing how many alerts each rule fired over the last 7 days.
- **Report** — pick a date range and see the total alerts, broken down per rule.
- **Config** — toggle data pulling and the rule engine on/off, or run either one right away.
- **Rules** — create, edit, and delete monitoring rules made up of conditions (e.g. amount > 50,000, dr/cr = credit).
- **Login / Signup / Forgot Password** — the usual auth pages, with password policy checks.

---

## Getting it running

You'll need **Python 3.10+**, a **MySQL server** on `localhost:3306`, and a terminal.

### 1. Set up a virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Linux / Mac
```

### 2. Install the dependencies

```bash
pip install -r requirements.txt
pip install mysqlclient
```

### 3. Create the database

In MySQL, run:

```sql
CREATE DATABASE soumadip_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

If your MySQL username or password differs from the defaults, update them in `session_1/session_1/settings.py`.

### 4. Migrate

```bash
cd session_1
python manage.py migrate
```

### 5. Load some transaction data

Create a superuser so you can log in:

```bash
python manage.py createsuperuser
```

Then either use the app (Config page → enable *Data Pulling* → hit **Pull Data**), or do it from the shell for a quicker bulk load:

```bash
python manage.py shell
```

```python
from accounts.data_pull import run_data_pull
count = run_data_pull()
print(f"{count} records inserted")
```

It pulls rows from `model/Bank_transactions.csv` into the `transaction_details` table. Each pull grabs 1,000 rows by default — tweak `ROWS_PER_PULL` in `accounts/data_pull.py` if you want more or less.

### 6. Start the server

```bash
python manage.py runserver
```

Then open http://127.0.0.1:8000/ and log in.

---

## Retraining the models (optional)

The pickle models ship pre-trained, but you can rebuild them from scratch:

```bash
cd model
python model_gst_refund.py
python model_high_value_credit_new_account.py
python model_New_account_followed_by_ATM_withdrowal.py
```

Each script reads its matching CSV, trains a decision-tree classifier, checks accuracy, and saves a fresh `.pickle`.

---

## How the rule engine works

1. The engine loads the three pickle models.
2. It picks up the next batch of transactions that haven't been processed yet.
3. For each transaction it runs all three models.
4. Any match becomes an `AlertDetail` row — the account, customer, rule that fired, and when it happened.
5. Those alerts show up on the dashboard and in the reports.

You can trigger a run manually from the Config page, and there's also a background scheduler (`accounts/scheduler.py`) that checks every 10 seconds.

---

## Project structure at a glance

```
Soumadip/
├── model/                     # ML training scripts, CSVs, saved models
│   ├── data_create/           # Scripts that generate synthetic transaction data
│   └── Decision Tree/         # Rendered decision-tree images
├── session_1/                 # Django web application
│   └── accounts/
│       ├── data_pull.py       # CSV → database loading
│       ├── rule_engine.py     # The three-model alert engine
│       ├── scheduler.py       # Background runner
│       ├── models.py          # Transaction, Rule, Config, Alert models
│       └── views/             # Dashboard, report, config, rules, auth pages
├── requirements.txt
└── soumadip_db_dump.sql
```

---

## Notes

- The `db.sqlite3` file in `session_1/` is a leftover from early development — the app actually talks to MySQL.
- The Excel files (`Gst_refunds.xlsx`, etc.) are just handy copies of the training data.
- This is an internship project, so it's built to demonstrate the flow end-to-end rather than to run a real bank. Treat the synthetic data as exactly that.

---

Made with Django, scikit-learn, and pandas. 
