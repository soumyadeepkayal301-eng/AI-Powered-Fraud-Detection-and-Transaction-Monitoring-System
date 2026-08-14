# Trains and saves a decision tree that flags high-value credits into brand-new accounts
import pickle
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.tree import plot_tree

# Read in the high-value credit dataset
# Every row is a transaction; the last column says whether it was flagged
df = pd.read_csv("High_value_credit_new_account.csv")

# Separate the features from the target
# All columns except the last feed the model; the last column is what we predict
x = df.iloc[:, :-1]
y = df.iloc[:, -1]

# Hold back 20% for testing so we can judge accuracy
# We train on 80% and keep the rest unseen, so the accuracy number is honest
x_train, x_test, y_train, y_test = train_test_split(
    x,
    y,
    test_size=0.2,
    random_state=42
)

# Fit the decision tree
# Ask the classifier to learn the patterns from the training data
clf = DecisionTreeClassifier(random_state=42)
clf.fit(x_train, y_train)

# Render the tree so we can eyeball it
# A visual of what the model learned, handy for sanity-checking the logic
plt.figure(figsize=(12, 8))
plot_tree(
    clf,
    filled=True,
    feature_names=x.columns,
    rounded=True
)
plt.title("Decision Tree Classifier")
plt.show()

# Check the model's accuracy
# Score it against the held-out test set and print how often it's right
accuracy = clf.score(x_test, y_test)
print(f"Model Accuracy: {accuracy:.2f}")

# Persist the trained model for later use
# Save it to a pickle file so the rule engine can load it without retraining
filename = "high_value_credit_new_account.pickle"
with open(filename, "wb") as f:
    pickle.dump(clf, f)