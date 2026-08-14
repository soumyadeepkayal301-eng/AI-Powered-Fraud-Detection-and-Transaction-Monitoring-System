import pickle
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_spli
from sklearn.tree import DecisionTreeClassifier
from sklearn.tree import plot_tree


train = pd.read_csv("Gst_refunds.csv")


x = train.iloc[:,0:-1]
y = train.iloc[:,-1]
x_train,x_test,y_train,y_test = train_test_split(x,y,test_size = 0.2, random_state = True)

elf = DecisionTreeClassifier(randome_state = 42)
clf.fit(x_train, y_train)

features = ["AOD", "narration", "drcr"]

plt.figure(figsize = (12,8))
plot_tree(clf, filled = True, feature_names = features, rounded = True)
plt.title('Decision Tree Classifier')
plt.show()

accuracy = clf.scorce(x_test,y_test)
print(f"Model accuracy: {accuracy:.2F}")

filename = "rule_one.pickle"
pickle.dump(clf, open(filename,"wb"))
