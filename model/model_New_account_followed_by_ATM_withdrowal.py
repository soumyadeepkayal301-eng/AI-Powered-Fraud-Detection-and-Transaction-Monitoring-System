# Trains and saves a decision tree that catches ATM withdrawals right after a new account opens
import pickle
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.tree import plot_tree

# Read in the new-account + ATM withdrawal dataset
# Each row is one transaction; the last column marks the suspicious ones
df = pd.read_csv("New_account_followed_by_ATM_withdrowal.csv")

# Separate the features from the target
# Everything before the last column is input; the last column is the label
x = df.iloc[:, :-1]
y = df.iloc[:, -1]

# Hold back 20% for testing so we can judge accuracy
# Train on 80%, test on the 20% the model never saw, for an honest score
x_train, x_test, y_train, y_test = train_test_split(
    x,
    y,
    test_size=0.2,
    random_state=42
)

# Fit the decision tree
# Let the classifier learn the suspicious patterns from the training data
clf = DecisionTreeClassifier(random_state=42)
clf.fit(x_train, y_train)

# Render the tree so we can eyeball it
# Drawing the learned tree makes it easy to see which features it leans on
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
# See how often the model is right on the data it didn't train on
accuracy = clf.score(x_test, y_test)
print(f"Model Accuracy: {accuracy:.2f}")

# Persist the trained model for later use
# Save it as a pickle so the rule engine can just load and run it
filename = "New_account_followed_by_ATM_withdrowal.pickle"
with open(filename, "wb") as f:
    pickle.dump(clf, f)