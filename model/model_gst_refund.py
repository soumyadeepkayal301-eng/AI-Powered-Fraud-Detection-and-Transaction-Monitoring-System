# Trains and saves a decision tree that flags GST Refund transactions
import pickle
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.tree import plot_tree

# Read in the GST refund dataset
# Each row is one transaction; the last column says whether it was suspicious
df = pd.read_csv("Gst_refunds.csv")

# Everything except the last column is features; the last column is the target
x = df.iloc[:, :-1]
y = df.iloc[:, -1]

# Hold back 20% for testing so we can check accuracy
# Train on 80% of the data and test on the 20% the model has never seen
x_train, x_test, y_train, y_test = train_test_split(
    x,
    y,
    test_size=0.2,
    random_state=42
)

# Fit the decision tree
# Teach the classifier the patterns hidden in the training data
clf = DecisionTreeClassifier(random_state=42)
clf.fit(x_train, y_train)

# Draw the tree so we can see what it learned
# A visual snapshot of the decisions the model makes along the way
plt.figure(figsize=(12, 8))
plot_tree(
    clf,
    filled=True,
    feature_names=x.columns,
    rounded=True
)
plt.title("Decision Tree Classifier")
plt.show()

# See how well the model did on the holdout set
# Compare its predictions against the true labels it never trained on
accuracy = clf.score(x_test, y_test)
print(f"Model Accuracy: {accuracy:.2f}")

# Save the trained model so we can reuse it later
# Write it to a pickle file the rule engine loads at runtime
filename = "gst_import.pickle"
with open(filename, "wb") as f:
    pickle.dump(clf, f)