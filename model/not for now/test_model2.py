import pickle
import time
import pandas as pd

# Kick off the timer
start_ts = time.time()

# Load the saved model
filename = "gst_import.pickle"

with open(filename, "rb") as file:
    loaded_model = pickle.load(file)


# Grab all the data from the DB

# Go through each transaction

# fetch them one at a time

# acn, cid, sfd, aod, drcr, channel, amount, occupation, narration, transaction_date

# We need ( aod[in number], narration[0/1 - 1 if GST is present, else 0], drcr [0/1] ) - 



# Some sample input to try out
test_data = pd.DataFrame({
    "AOD": [91],
    "narration": [0],
    "drcr": [1]
})

# Run the prediction
prediction = loaded_model.predict(test_data)

print("Prediction:", prediction[0])

# Stop the timer
end_ts = time.time()
print(f"Prediction Time [s]: {end_ts - start_ts:.3f}")