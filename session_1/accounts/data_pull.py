# Pulls data from the CSV in batches and loads it into the database
from decimal import Decimal
from pathlib import Path

import pandas as pd
from django.db import transaction

# Where the bank transactions CSV lives
CSV_PATH = Path(__file__).resolve().parent.parent.parent / 'model' / 'Bank_transactions.csv'
ROWS_PER_PULL = 1000  # How many rows each pull inserts at a time


def push_dataframe_to_db(df):
    """Turn a DataFrame into TransactionDetail rows and bulk insert them.

    Walks every row in the DataFrame, builds a TransactionDetail model
    instance from the columns (coercing types as we go, like turning
    amounts into Decimals), and inserts them all in one atomic batch.
    If anything fails mid-way, the whole insert rolls back so we don't
    end up with a half-loaded set of records. Returns how many rows landed.
    """
    from .models import TransactionDetail

    records = []
    for _, row in df.iterrows():
        records.append(TransactionDetail(
            acn=str(row['acn']),
            cid=str(row['cid']),
            sfd=str(row['sfd']),
            aod=row['aod'],
            drcr=int(row['drcr']),
            channel=str(row['channel']),
            amount=Decimal(str(row['amount'])),
            occupation=str(row['occupation']),
            narration=str(row['narration']),
            transaction_date=row['transaction_date'],
            gst_import=int(row['gst_import']),
        ))

    # Wrap the bulk insert in a transaction so it either all lands or none does
    with transaction.atomic():
        TransactionDetail.objects.bulk_create(records)

    return len(records)


# We track our progress in this file so each pull picks up where the last one left off
OFFSET_FILE = Path(__file__).resolve().parent / '.pull_offset'


def _read_offset():
    """Read the current pull offset from the offset file.

    The offset is just a number telling us which row of the CSV we
    last imported. If the file doesn't exist yet, we assume we're
    starting from the very beginning (offset zero).
    """
    if OFFSET_FILE.exists():
        return int(OFFSET_FILE.read_text().strip())
    return 0


def _write_offset(offset):
    """Write the pull offset to the offset file.

    Saves how far through the CSV we've got so the next pull can pick
    up exactly where this one stopped.
    """
    OFFSET_FILE.write_text(str(offset))


def run_data_pull():
    """Pull the next batch of CSV rows into the database.

    The main entry point called from the Config page or the shell.
    Reads the CSV, figures out where we left off, slices out the next
    ROWS_PER_PULL chunk, inserts it, and records the new offset. If
    we've reached the end of the file we loop around to the start so
    repeated pulls keep the data flowing.
    """
    from .models import TransactionDetail

    df = pd.read_csv(CSV_PATH)
    total_rows = len(df)

    offset = _read_offset()
    # If we've already gone through every row, loop back to the start
    if offset >= total_rows:
        offset = 0

    end = min(offset + ROWS_PER_PULL, total_rows)
    subset = df.iloc[offset:end]

    count = push_dataframe_to_db(subset)

    _write_offset(end)

    return count
