import pandas as pd
import numpy as np
import gc
from catboost import CatBoostClassifier, Pool
from sklearn.model_selection import train_test_split

print("Loading data...")

# Charger en float32 directement
df = pd.read_csv(r"C:\Users\chaie\Downloads\df.csv")
print("Columns:")
print(df.columns)


# Séparer X et y
# 4️⃣ Séparer les features et la cible
X = df.drop(columns=['diseases', 'diseases_clean'])
y = df['diseases_clean']

import re
X.columns=[
    re.sub(r'[^A-Za-z0-9_]+','_',col)
    for col in X.columns
]

from sklearn.preprocessing import LabelEncoder

le = LabelEncoder()
y_encoded = le.fit_transform(y)


print("Splitting...")
# 6️⃣ Split train/test stratifié pour conserver la proportion de chaque maladie
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
)

print("Train shape:", X_train.shape)
print("Test shape:", X_test.shape)

# Libérer mémoire
del X
gc.collect()

print("Creating Pool...")
train_pool = Pool(X_train, y_train)
valid_pool = Pool(X_test, y_test)

del X_train, X_test
gc.collect()

print("Training model...")


# 6️⃣ Définir le modèle CatBoost (optimisé pour RAM/CPU)
model = CatBoostClassifier(
    iterations=250,      # réduire les itérations
    depth=6,             # réduire la profondeur
    learning_rate=0.3,
    loss_function='MultiClass',
    eval_metric='MultiClass',
    task_type="GPU",     # CPU (GPU si dispo)
    max_bin=64,          # moins de RAM
    thread_count=1,      # limite le nombre de threads
    verbose=10,
    early_stopping_rounds=30
)

model.fit(
    train_pool,
    eval_set=valid_pool,
    early_stopping_rounds=30
)

print("Saving model...")
model.save_model("catboost_model.cbm")

print("Done.")
