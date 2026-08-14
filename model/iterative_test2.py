# Iterative test: runs the GST refund model over the bank transactions CSV
import pickle
import time
import pandas as pd
from datetime import datetime

# Kick off the timer
# We time the whole run so we can report how long testing took
start_ts = time.time()

# Pull in the saved GST model so we can reuse it
# Load the pickle that model_gst_refund.py produced during training
filename = "gst_import.pickle"
with open(filename, "rb") as file:
    loaded_model = pickle.load(file)

# Read in the transactions CSV
# These are the real bank transactions we want to check one by one
transactions = pd.read_csv("Bank_transactions.csv")

print(f"Total Transactions : {len(transactions)}")
print("-" * 60)

today = datetime.today().date()
match_count = 0

# Walk through every transaction and run a prediction
for index, row in transactions.iterrows():

    # Work out how old the account is, in days
    # The model wants AOD as a number of days, so compute it from the opening date
    try:
        account_open_date = pd.to_datetime(row["aod"])
        aod_days = (pd.Timestamp.today() - account_open_date).days
    except Exception:
        aod_days = 99999

    # Does the narration mention GST? (case doesn't matter)
    # The model expects a 0/1 flag rather than the raw text
    narration = str(row["narration"]).upper()
    narration_flag = 1 if "GST" in narration else 0

    # Grab the DR/CR flag (the model wants Credit=0, Debit=1)
    drcr_flag = int(row["drcr"])

    # Build the input row the model expects
    # One-row DataFrame with exactly the columns the pickle was trained on
    model_input = pd.DataFrame({
        "AOD": [aod_days],
        "narration": [narration_flag],
        "drcr": [drcr_flag]
    })

    # Make the prediction
    # 1 means suspicious; 0 means the model thinks it's fine
    prediction = loaded_model.predict(model_input)[0]

    if prediction == 1:
        match_count += 1
        print(f"\nMATCH FOUND (Row {index + 1})")
        print("--------------------------------------")
        print("Account No :", row["acn"])
        print("Customer ID:", row["cid"])
        print("AOD Days   :", aod_days)
        print("Narration  :", row["narration"])
        print("DRCR       :", row["drcr"])
        print("Amount     :", row["amount"])
        print("Prediction :", prediction)

# Wrap up with a summary
# Tally up how many transactions the model flagged as suspicious
print("\n" + "=" * 60)
print("Total Matching Transactions :", match_count)

end_ts = time.time()
print(f"Execution Time : {end_ts - start_ts:.3f} sec")