import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from catboost import CatBoostClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)
from collections import Counter

# ============================
# Préparation dossiers
# ============================
os.makedirs("modelsV2", exist_ok=True)
os.makedirs("reportsV2", exist_ok=True)


# ============================
# Charger dataset
# ============================
df = pd.read_csv(r"C:\Users\chaie\Downloads\df.csv")
features = [col for col in df.columns if col not in ['diseases','diseases_clean']]

# ============================
# Création groupes
# ============================
class_counts = df["diseases"].value_counts()
frequent_classes = class_counts[class_counts > 700].index
medium_classes = class_counts[(class_counts <= 700) & (class_counts >= 100)].index
rare_classes = class_counts[class_counts < 100].index

frequent_data = df[df["diseases"].isin(frequent_classes)]
medium_data   = df[df["diseases"].isin(medium_classes)]
rare_data     = df[df["diseases"].isin(rare_classes)]

# Nettoyer Rare (supprimer classes à 1 exemple)
valid_rare_classes = rare_data["diseases"].value_counts()[rare_data["diseases"].value_counts() > 1].index
rare_data = rare_data[rare_data["diseases"].isin(valid_rare_classes)].copy()
rare_data.to_csv("rare_data_cleaned.csv", index=False)

# ============================
# Fonction pour créer class_weights
# ============================
def get_class_weights(y):
    counter = Counter(y)
    n = len(y)
    k = len(counter)
    return {cls: n / (k * count) for cls, count in counter.items()}

# ============================
# Fonction entraînement modèle
# ============================
def train_model(data, group_name, iterations, depth, lr=0.05):
    print(f"\n========== Training {group_name} ==========\n")
    X = data[features]
    y = data['diseases']

    strat = y if y.value_counts().min() > 1 else None
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=strat, random_state=42
    )

    # class_weights
    class_weights = get_class_weights(y_train)

    model = CatBoostClassifier(
        iterations=iterations,
        depth=depth,
        learning_rate=lr,
        l2_leaf_reg=7,
        loss_function='MultiClass',
        class_weights=class_weights,
        random_seed=42,
        verbose=100
    )

    model.fit(
        X_train, y_train,
        eval_set=(X_test, y_test),
        early_stopping_rounds=100
    )

    # Sauvegarde
    model_path = f"modelsV2/{group_name.lower()}_model2.cbm"
    model.save_model(model_path)
    print(f"{group_name} model saved at {model_path}")

    # ============================
    # Évaluation
    # ============================
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
    recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)

    print(f"{group_name} Accuracy: {acc:.4f}, Precision: {precision:.4f}, Recall: {recall:.4f}, F1: {f1:.4f}")

    # Matrice de confusion
    cm = confusion_matrix(y_test, y_pred)
    plt.figure(figsize=(10,8))
    sns.heatmap(cm, cmap="Blues", cbar=True)
    plt.title(f"{group_name} Confusion Matrix")
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.savefig(f"reportsV2/{group_name.lower()}_confusion2.png")
    plt.close()

    return model

# ============================
# Entraîner modèles
# ============================


frequent_model = train_model(frequent_data, "Frequent", iterations=4000, depth=8,lr=0.03)
#medium_model   = train_model(medium_data, "Medium", iterations=3000, depth=7,lr=0.04)
#rare_model     = train_model(rare_data, "Rare", iterations=4000, depth=6, lr=0.03)

# ============================
# Exemple d'utilisation : Top-K pour Rare
# ============================
def top_k_predict(model, X, k=5):
    proba = model.predict_proba(X)
    top_k = np.argsort(proba, axis=1)[:, -k:]
    return top_k

# ============================
# Sauvegarde métriques
# ============================
all_metrics = []
for group_name, model, data in zip(
    ["Frequent", "Medium", "Rare"],
    [frequent_model]#,medium_model, rare_model],
    [frequent_data]#, medium_data, rare_data]
):
    X = data[features]
    y = data['diseases']
    y_pred = model.predict(X)
    acc = accuracy_score(y, y_pred)
    precision = precision_score(y, y_pred, average='weighted', zero_division=0)
    recall = recall_score(y, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y, y_pred, average='weighted', zero_division=0)
    all_metrics.append({
        "Group": group_name,
        "Accuracy": acc,
        "Precision": precision,
        "Recall": recall,
        "F1": f1
    })

metrics_df = pd.DataFrame(all_metrics)
metrics_df.to_csv("reportsV2/metrics_final.csv", index=False)
print("\n=== All metrics saved in reports/metrics_final.csv ===")