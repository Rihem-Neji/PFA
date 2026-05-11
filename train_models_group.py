import os
import pandas as pd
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

# ============================
# Préparation dossiers
# ============================

os.makedirs("models", exist_ok=True)
os.makedirs("reports", exist_ok=True)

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

# ==========================================
# CLEAN RARE DATA (remove classes with 1 sample)
# ==========================================

print("Before cleaning Rare shape:", rare_data.shape)

class_counts_rare = rare_data["diseases"].value_counts()

valid_classes = class_counts_rare[class_counts_rare > 1].index

rare_data = rare_data[rare_data["diseases"].isin(valid_classes)].copy()

print("After cleaning Rare shape:", rare_data.shape)
print("Remaining Rare classes:", rare_data["diseases"].nunique())

# Sauvegarde du nouveau dataset nettoyé
rare_data.to_csv("rare_data_cleaned.csv", index=False)

print("Rare cleaned dataset saved as rare_data_cleaned.csv")

# ============================
# Liste pour stocker métriques
# ============================

all_metrics = []

# ============================
# Fonction entraînement
# ============================

def train_group_model(data, group_name):

    print(f"\n========== Training {group_name} ==========\n")

    X = data[features]
    y = data['diseases']

    strat = y if y.value_counts().min() > 1 else None

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.2,
        stratify=strat,
        random_state=42
    )

    # Hyperparamètres
    if group_name == "Frequent":
        depth = 8
        iterations = 2000
    elif group_name == "Medium":
        depth = 7
        iterations = 1500
    else:
        depth = 6
        iterations = 2000
    model = CatBoostClassifier(
        iterations=iterations,
        depth=depth,
        learning_rate=0.05,
        l2_leaf_reg=7,
        auto_class_weights='Balanced',
        loss_function='MultiClass',
        random_seed=42,
        verbose=200
    )

    model.fit(
        X_train, y_train,
        eval_set=(X_test, y_test),
        early_stopping_rounds=100
    )

    # Sauvegarde modèle
    model_path = f"models/{group_name.lower()}_model.cbm"
    model.save_model(model_path)

    # ============================
    # Évaluation
    # ============================

    y_pred = model.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average='macro')
    recall = recall_score(y_test, y_pred, average='macro')
    f1 = f1_score(y_test, y_pred, average='macro')

    print(f"{group_name} Accuracy:", acc)

    # Ajouter au tableau global
    all_metrics.append({
        "Group": group_name,
        "Accuracy": acc,
        "Precision_macro": precision,
        "Recall_macro": recall,
        "F1_macro": f1
    })

    # ============================
    # Matrice de confusion
    # ============================

    cm = confusion_matrix(y_test, y_pred)

    plt.figure(figsize=(10,8))
    sns.heatmap(cm, cmap="Blues", cbar=True)
    plt.title(f"{group_name} Confusion Matrix")
    plt.xlabel("Predicted")
    plt.ylabel("Actual")

    plt.savefig(f"reports/{group_name.lower()}_confusion.png")
    plt.close()

    print(f"{group_name} model + reports saved.")

# ============================
# Entraîner les 3 modèles
# ============================

#train_group_model(frequent_data, "Frequent")
#train_group_model(medium_data, "Medium")
train_group_model(rare_data, "Rare")

# ============================
# Sauvegarde métriques CSV
# ============================

metrics_df = pd.DataFrame(all_metrics)
metrics_df.to_csv("reports/metrics.csv", index=False)

print("\n=== All models trained. Metrics saved in reports/metrics.csv ===")