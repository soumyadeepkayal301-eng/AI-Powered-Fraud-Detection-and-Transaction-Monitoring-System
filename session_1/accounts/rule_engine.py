# The rule engine — loads our ML models and flags suspicious transactions
import json
import pickle
from datetime import datetime
from pathlib import Path

import pandas as pd
from django.db import transaction

# Where the trained ML models live
BASE_DIR = Path(__file__).resolve().parent.parent.parent / 'model'
ROWS_PER_RUN = 20  # How many unprocessed records we handle in each run

# Settings for the three ML models the rule engine relies on
PICKLE_CONFIG = [
    {'key': 'gst_import', 'file': 'gst_import.pickle', 'rule_id': 1, 'rule_name': 'GST Refund'},
    {'key': 'high_value_credit', 'file': 'high_value_credit_new_account.pickle', 'rule_id': 2, 'rule_name': 'High Value Credit New Account'},
    {'key': 'new_account_atm', 'file': 'New_account_followed_by_ATM_withdrowal.pickle', 'rule_id': 3, 'rule_name': 'New Account Followed By ATM Withdrawal'},
]


def _load_models():
    """Load all three pickle models from disk.

    Each model lives in its own .pickle file under the model folder.
    We read them all up front and hand them back in a dict keyed by
    the short names we use elsewhere, so the rest of the engine never
    has to worry about where the files actually live.
    """
    models = {}
    for cfg in PICKLE_CONFIG:
        path = BASE_DIR / cfg['file']
        with open(path, 'rb') as f:
            models[cfg['key']] = pickle.load(f)
    return models


STATS_FILE = Path(__file__).resolve().parent / '.rule_engine_stats.json'


def _save_stats(last_batch_count, alerts_generated):
    """Save rule engine execution statistics to a JSON file.

    After each run we jot down how many records were processed, how
    many alerts were raised, and when the run happened. The dashboard
    and the scheduler read this file later to show the last-run status.
    """
    from .models import TransactionDetail, AlertDetail
    stats = {
        'records_processed': TransactionDetail.objects.filter(is_processed='Y').count(),
        'alerts_generated': AlertDetail.objects.count(),
        'last_run': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    }
    STATS_FILE.write_text(json.dumps(stats))


def get_last_run_stats():
    """Grab the stats from the most recent rule engine run.

    Pulls the numbers from the stats file so the UI can show how many
    records have been processed so far, how many alerts exist, and when
    the engine last ran. If the file isn't there yet (say, on the very
    first boot), we fall back to sensible defaults like "Never".
    """
    from .models import TransactionDetail, AlertDetail
    stats = {
        'records_processed': TransactionDetail.objects.filter(is_processed='Y').count(),
        'alerts_generated': AlertDetail.objects.count(),
        'last_run': 'Never',
    }
    if STATS_FILE.exists():
        saved = json.loads(STATS_FILE.read_text())
        stats['last_run'] = saved.get('last_run', 'Never')
    return stats


def reset_stats(delete_all=False):
    """Reset alerts and optionally delete all transaction records.

    This is the "start over" button. By default it only wipes the alerts
    and marks every transaction as unprocessed so the engine re-examines
    everything. Pass delete_all=True and it will also drop the transaction
    records themselves, giving you a completely clean slate.
    """
    from .models import TransactionDetail, AlertDetail
    AlertDetail.objects.all().delete()
    if delete_all:
        TransactionDetail.objects.all().delete()
    else:
        TransactionDetail.objects.all().update(is_processed='N')
    STATS_FILE.write_text(json.dumps({'records_processed': 0, 'alerts_generated': 0, 'last_run': 'Never'}))


def _get_rule_name_map():
    """Build a mapping of rule_id to the latest rule name from the database.

    The models are keyed by fixed rule IDs (1, 2, 3), but the display name
    may have been edited in the rules page. This looks up the current name
    for each ID from the database and falls back to the default name if no
    matching rule exists yet.
    """
    from .models import Rule
    name_map = {}
    for cfg in PICKLE_CONFIG:
        rule = Rule.objects.filter(name=cfg['rule_name']).first()
        name_map[cfg['rule_id']] = rule.name if rule else cfg['rule_name']
    return name_map


def run_rule_engine():
    """Run the whole monitoring pass: score transactions and raise alerts.

    The heart of the project. It grabs the next batch of transactions that
    haven't been looked at yet, turns them into the features each model
    expects, runs all three models over them, and writes an AlertDetail row
    for every match — while making sure we never flag the same (account,
    rule) combination twice. Everything lands in one database transaction
    so the alert + "processed" flag either both commit or neither does.
    """
    from .models import TransactionDetail, AlertDetail

    # Pull in the models and the rule-id-to-name lookup
    models = _load_models()
    rule_names = _get_rule_name_map()

    # Grab the next batch of records that haven't been processed yet
    qs = TransactionDetail.objects.filter(is_processed='N')[:ROWS_PER_RUN]
    if not qs.exists():
        # Nothing waiting for us, so just record an empty run and bail
        _save_stats(0, 0)
        return 0

    # Turn the queryset into a DataFrame so the models can digest it
    rows = list(qs.values('id', 'acn', 'cid', 'aod', 'drcr', 'channel', 'amount', 'narration'))
    df = pd.DataFrame(rows)

    today = pd.Timestamp.today()

    # Total up the running credit and debit amounts for each account
    account_agg = df.groupby('acn').agg(
        cummulative_credit=('amount', lambda x: x[df.loc[x.index, 'drcr'] == 1].sum()),
        cummulative_debit=('amount', lambda x: x[df.loc[x.index, 'drcr'] == 0].sum()),
    ).reset_index()
    df = df.merge(account_agg, on='acn', how='left')

    # Build the input features the models expect out of the raw fields
    df['aod_days'] = (today - pd.to_datetime(df['aod'])).dt.days
    df['narration_flag'] = df['narration'].fillna('').str.upper().str.contains('GST').astype(int)
    df['drcr_flag'] = df['drcr'].astype(int)
    df['channel_flag'] = (df['channel'].fillna('').str.upper() == 'ATM').astype(int)

    # Remember which (account, rule) alerts already exist so we don't double-flag
    existing = set(AlertDetail.objects.values_list('acn', 'rule_id'))
    alerts = []

    # Model 1 — GST refund checks, fed with [AOD, narration, drcr]
    inp1 = pd.DataFrame({
        'AOD': df['aod_days'],
        'narration': df['narration_flag'],
        'drcr': df['drcr_flag'],
    })
    for i, pred in enumerate(models['gst_import'].predict(inp1)):
        if pred == 1:
            key = (df.iloc[i]['acn'], 1)
            if key not in existing:
                alerts.append(AlertDetail(
                    acn=df.iloc[i]['acn'], cid=df.iloc[i]['cid'],
                    rule_id=1, rule_name=rule_names[1],
                ))
                existing.add(key)

    # Model 2 — big credits into brand-new accounts, fed with [AOD, narration, cumulative_credit]
    inp2 = pd.DataFrame({
        'AOD': df['aod_days'],
        'narration': df['narration_flag'],
        'cummulative_credit_amount': df['cummulative_credit'],
    })
    for i, pred in enumerate(models['high_value_credit'].predict(inp2)):
        if pred == 1:
            key = (df.iloc[i]['acn'], 2)
            if key not in existing:
                alerts.append(AlertDetail(
                    acn=df.iloc[i]['acn'], cid=df.iloc[i]['cid'],
                    rule_id=2, rule_name=rule_names[2],
                ))
                existing.add(key)

    # Model 3 — ATM withdrawals right after opening, fed with [AOD, cum_cr, cum_dr, channel]
    inp3 = pd.DataFrame({
        'AOD': df['aod_days'],
        'cummulative_cr_amount': df['cummulative_credit'],
        'cummulative_dr_amount': df['cummulative_debit'],
        'channel': df['channel_flag'],
    })
    for i, pred in enumerate(models['new_account_atm'].predict(inp3)):
        if pred == 1:
            key = (df.iloc[i]['acn'], 3)
            if key not in existing:
                alerts.append(AlertDetail(
                    acn=df.iloc[i]['acn'], cid=df.iloc[i]['cid'],
                    rule_id=3, rule_name=rule_names[3],
                ))
                existing.add(key)

    ids = [row['id'] for row in rows]

    # Write alerts and flag records as processed in one atomic transaction
    with transaction.atomic():
        AlertDetail.objects.bulk_create(alerts)
        TransactionDetail.objects.filter(id__in=ids).update(is_processed='Y')

    _save_stats(len(rows), len(alerts))
    return len(alerts)
