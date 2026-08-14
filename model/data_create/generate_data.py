import random
import pandas as pd
from datetime import datetime, timedelta

# ==========================================
# CONFIGURATION
# ==========================================

NUM_ACCOUNTS = 4000
MIN_TRANSACTIONS = 10
MAX_TRANSACTIONS = 40

START_DATE = datetime(2026, 4, 1)
END_DATE = datetime(2026, 12, 31)

# ==========================================
# CHANNELS
# ==========================================

channels = [
    "ATM",
    "UPI",
    "NEFT",
    "RTGS",
    "IMPS",
    "Branch",
    "Internet Banking"
]

# ==========================================
# OCCUPATIONS
# ==========================================

occupations = [
    "Student",
    "Salaried",
    "Business",
    "Self-Employed",
    "Farmer",
    "Retired"
]

# ==========================================
# SOURCE OF FUND
# ==========================================

income_sources = [
    "Salary",
    "Business",
    "Investment",
    "Cash",
    "Loan"
]

# ==========================================
# TRANSACTION TYPES
#
# narration :
# (minimum amount,
#  maximum amount,
#  drcr)
#
# drcr
# 1 = Credit
# 0 = Debit
# ==========================================

transaction_types = {

    # ---------------- CREDIT ----------------

    "Salary Credit": (25000, 120000, 1),
    "Cash Deposit": (1000, 300000, 1),
    "GST Refund": (1000, 30000, 1),
    "Interest Credit": (100, 5000, 1),
    "Business Credit": (5000, 500000, 1),
    "Cheque Deposit": (5000, 300000, 1),
    "Dividend": (500, 30000, 1),
    "Tax Refund": (1000, 100000, 1),
    "Premature": (10000, 500000, 1),

    # ---------------- DEBIT ----------------

    "ATM Withdrawal": (500, 20000, 0),
    "UPI Payment": (50, 5000, 0),
    "Electricity Bill": (500, 10000, 0),
    "Online Shopping": (300, 50000, 0),
    "Insurance Premium": (2000, 50000, 0),
    "Loan EMI": (3000, 60000, 0),
    "Restaurant": (200, 5000, 0),
    "Fuel": (500, 6000, 0),
    "Medical": (300, 30000, 0),
    "Mobile Recharge": (99, 3000, 0),
    "Water Bill": (200, 5000, 0),
    "Broadband Bill": (500, 5000, 0),
    "Travel Booking": (1000, 80000, 0),
    "Hotel Booking": (1500, 120000, 0),
    "POS Purchase": (100, 15000, 0),
    "Rent Payment": (5000, 60000, 0),
    "Mutual Fund SIP": (1000, 100000, 0),
    "Shopping Mall": (500, 30000, 0)
}

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def random_aod():
    """
    Generate Account Opening Date (AOD)
    between today and the previous 365 days.

    Picks a random age up to a year old and works backwards from today,
    so each generated account gets its own plausible opening date.
    """
    age = random.randint(1, 365)
    return datetime.today() - timedelta(days=age)


def random_transaction_date(aod):
    """
    Generate a transaction date that is
    AFTER the account opening date.

    We never want a transaction dated before the account even existed,
    so the lower bound is the account opening date (clamped into the
    simulation window) and we roll a random day from there to the end
    of the year.
    """

    start = max(aod, START_DATE)

    if start > END_DATE:
        start = END_DATE

    days = (END_DATE - start).days

    if days <= 0:
        return start

    return start + timedelta(days=random.randint(0, days))


def generate_channel(narration):
    """
    Choose the most realistic transaction channel.

    Certain narrations almost always come through a specific channel —
    an ATM withdrawal comes from an ATM, a UPI payment comes over UPI,
    and so on. This maps the narration to the channel a real customer
    would actually use, falling back to a random channel for anything
    we don't have a strong opinion about.
    """

    if narration == "ATM Withdrawal":
        return "ATM"

    elif narration == "UPI Payment":
        return "UPI"

    elif narration in [
        "Salary Credit",
        "GST Refund",
        "Interest Credit",
        "Dividend",
        "Tax Refund"
    ]:
        return random.choice([
            "NEFT",
            "RTGS",
            "Internet Banking"
        ])

    elif narration in [
        "Cash Deposit",
        "Cheque Deposit"
    ]:
        return "Branch"

    elif narration in [
        "Loan EMI",
        "Insurance Premium",
        "Mutual Fund SIP",
        "Electricity Bill",
        "Water Bill",
        "Broadband Bill"
    ]:
        return "Internet Banking"

    else:
        return random.choice(channels)


def generate_transaction():
    """
    Generate ONE random transaction.

    Picks a random narration from the known transaction types, looks up
    its allowed amount range and whether it's a credit or debit, then
    picks an amount and the channel that narration would realistically
    use. Returns the four pieces the caller needs to build a row.
    """

    narration = random.choice(list(transaction_types.keys()))

    minimum, maximum, drcr = transaction_types[narration]

    amount = random.randint(minimum, maximum)

    channel = generate_channel(narration)

    return narration, amount, drcr, channel


def generate_account():
    """
    Generate account level information.
    These values remain fixed for all
    transactions of the account.

    Every account gets a random account number, customer ID, occupation,
    source of funds, and opening date. These stay constant across all of
    that account's transactions so the dataset has believable per-account
    continuity.
    """

    account = {

        "acn": random.randint(1000000000, 9999999999),

        "cid": random.randint(10000, 99999),

        "occupation": random.choice(occupations),

        "sfd": random.choice(income_sources),

        "aod": random_aod()

    }

    return account


def transaction_count():
    """
    Number of transactions for one account.

    Rolls a random count within the configured bounds so different
    accounts have different activity levels, like real customers do.
    """

    return random.randint(
        MIN_TRANSACTIONS,
        MAX_TRANSACTIONS
    )


# ==========================================
# GENERATE TRANSACTIONS
# ==========================================

rows = []

for account_no in range(NUM_ACCOUNTS):

    # -----------------------------
    # Set up one account
    # -----------------------------
    account = generate_account()

    acn = account["acn"]
    cid = account["cid"]
    occupation = account["occupation"]
    sfd = account["sfd"]
    aod = account["aod"]

    # How many transactions this account will get
    total_transactions = transaction_count()

    # Scratch list to hold this account's transactions
    account_transactions = []

    for txn in range(total_transactions):

        # Pull one random transaction
        narration, amount, drcr, channel = generate_transaction()

        # Pick a date for the transaction
        txn_date = random_transaction_date(aod)

        account_transactions.append({

            "acn": acn,
            "cid": cid,
            "sfd": sfd,
            "aod": aod.strftime("%Y-%m-%d"),

            "drcr": drcr,
            "channel": channel,
            "amount": amount,

            "occupation": occupation,
            "narration": narration,

            "transaction_date": txn_date.strftime("%Y-%m-%d"),

            # just a random number
            "gst_import": random.randint(0, 1)

        })

    # ------------------------------------
    # Rule 1: throw in a GST Refund for brand-new accounts
    # ------------------------------------
    aod_age = (datetime.today() - aod).days
    if aod_age < 90 and random.random() < 0.35:
        txn_date = random_transaction_date(aod)
        account_transactions.append({
            "acn": acn,
            "cid": cid,
            "sfd": sfd,
            "aod": aod.strftime("%Y-%m-%d"),
            "drcr": 1,
            "channel": random.choice(["NEFT", "RTGS", "Internet Banking"]),
            "amount": random.randint(1000, 30000),
            "occupation": occupation,
            "narration": "GST Refund",
            "transaction_date": txn_date.strftime("%Y-%m-%d"),
            "gst_import": 1
        })

    # ------------------------------------
    # Line the transactions up by date
    # ------------------------------------
    account_transactions.sort(
        key=lambda x: x["transaction_date"]
    )

    # Append to the full dataset
    rows.extend(account_transactions)

print(f"Generated {len(rows)} transactions.")

# ==========================================
# CREATE DATAFRAME
# ==========================================

df = pd.DataFrame(rows)

# ==========================================
# SORT DATA
# ==========================================

df = df.sort_values(
    by=["acn", "transaction_date"]
).reset_index(drop=True)

# ==========================================
# SAVE CSV
# ==========================================

file_name = "Bank_transactions.csv"

df.to_csv(
    file_name,
    index=False
)

# ==========================================
# SUMMARY
# ==========================================

print("\n======================================")
print("      BANK DATASET GENERATED")
print("======================================")

print(f"CSV File           : {file_name}")
print(f"Accounts           : {df['acn'].nunique()}")
print(f"Transactions       : {len(df)}")

print(f"Credit Transactions: {(df['drcr'] == 1).sum()}")
print(f"Debit Transactions : {(df['drcr'] == 0).sum()}")

print("\nFirst 10 Transactions\n")
print(df.head(10))

print("\nDataset Info\n")
print(df.info())

print("\n======================================")
print("Generation Complete.")
print("======================================")