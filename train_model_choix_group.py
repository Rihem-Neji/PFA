# train_group_model.py

import os
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.model_selection import train_test_split

os.makedirs("models", exist_ok=True)

# Load data
df = pd.read_csv(r"C:\Users\chaie\Downloads\df.csv")

features = [col for col in df.columns if col not in ['diseases','diseases_clean']]

# Create groups
class_counts = df["diseases"].value_counts()

frequent_classes = class_counts[class_counts > 700].index
medium_classes = class_counts[(class_counts <= 700) & (class_counts >= 100)].index

def assign_group(disease):
    if disease in frequent_classes:
        return "Frequent"
    elif disease in medium_classes:
        return "Medium"
    else:
        return "Rare"

df["group_label"] = df["diseases"].apply(assign_group)

# Train
X = df[features]
y = df["group_label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, stratify=y, test_size=0.2, random_state=42
)

model = CatBoostClassifier(
    iterations=20000,
    depth=10,
    learning_rate=0.03,
    l2_leaf_reg=7,
    loss_function='MultiClass',
    random_seed=42,
    verbose=100
)

model.fit(X_train, y_train, eval_set=(X_test, y_test), early_stopping_rounds=300)

model.save_model("models/choix_group_model.cbm")

print("✅ Choix Group model trained & saved")