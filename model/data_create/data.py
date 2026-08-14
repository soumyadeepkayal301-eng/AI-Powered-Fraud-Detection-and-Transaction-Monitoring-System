# Tiny data generator that writes a CSV full of random bank transactions
import random
import pandas as pd
from datetime import datetime, timedelta

# Settings
num_transactions = 10000  # How many transactions to churn out

# Allowed values for the categorical columns
channels = ["ATM", "UPI", "NEFT", "RTGS", "IMPS", "Branch", "Internet Banking"]
occupations = [
    "Student", "Salaried", "Business",
    "Self-Employed", "Farmer", "Retired"
]
narrations = [
    "Salary Credit",
    "ATM Withdrawal",
    "UPI Payment",
    "Cash Deposit",
    "Electricity Bill",
    "Online Shopping",
    "GST Refund",
    "Insurance Premium",
    "Interest Credit",
    "Loan EMI"
]

def random_aod():
    """Pick a random account opening date within the last 120 days.

    We just roll a random age up to four months back and subtract it
    from today, so the generated accounts look reasonably fresh rather
    than all being opened on the same day.
    """
    age_days = random.randint(0, 120)
    opening_date = datetime.today() - timedelta(days=age_days)
    return opening_date.strftime("%Y-%m-%d")

def random_transaction_date():
    """Pick a random transaction date between April 2026 and Dec 2026.

    Chooses a random day inside the project's simulation window and
    returns it as a string, keeping the dates spread across the year
    instead of bunching up.
    """
    start = datetime(2026, 4, 1)
    end = datetime(2026, 12, 31)
    days = (end - start).days
    return (start + timedelta(days=random.randint(0, days))).strftime("%Y-%m-%d")

rows = []

for i in range(num_transactions):
    amount = round(random.uniform(50000, 800000), 2)

    row = {
        "acn": random.randint(1000000000, 9999999999),  # account numbers are 10 digits
        "cid": random.randint(10000, 99999),            # customer IDs are 5 digits
        "sfd": random.choice(["Salary", "Business", "Loan", "Cash", "Investment"]),
        "aod": random_aod(),
        "drcr": random.randint(0, 1),   # 0 means debit, 1 means credit
        "channel": random.choice(channels),
        "amount": amount,
        "occupation": random.choice(occupations),
        "narration": random.choice(narrations),
        "transaction_date": random_transaction_date(),
        "gst_import": random.randint(0, 1)  # the target column, just a placeholder for now
    }

    rows.append(row)

# Turn the rows into a DataFrame and dump it to a CSV
df = pd.DataFrame(rows)
df.to_csv("Bank_transactions.csv", index=False)

print(df.head())
print(f"\nGenerated {len(df)} transactions.")