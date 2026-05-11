# =====================================================
# test_final.py - VERSION AVEC QUESTIONS DYNAMIQUES
# =====================================================

import os
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from intelligent_symptom_selector import IntelligentSymptomSelector
from generate_questions import generate_question
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')

# ===================== PATHS =====================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

GROUP_MODEL_PATH = os.path.join(BASE_DIR, "models", "choix_group_model.cbm")

SPECIALIZED_MODELS_PATH = {
    "Frequent": os.path.join(BASE_DIR, "modelsV2", "frequent_model.cbm"),
    "Medium":   os.path.join(BASE_DIR, "modelsV2", "medium_model.cbm"),
    "Rare":     os.path.join(BASE_DIR, "modelsV2", "rare_model.cbm")
}

# ===================== SELECTOR =====================
print("🚀 Chargement du système intelligent...\n")
selector = IntelligentSymptomSelector()

# ===================== INTERFACE =====================
print("="*80)
print("🤖 QUESTIONNAIRE MÉDICAL INTELLIGENT (LLM)")
print("="*80)

# ===================== ZONE =====================
print("\nQ1: Où ressentez-vous principalement les symptômes ?")
print("1 = Tête     2 = Abdomen     3 = Thorax     4 = Membres     5 = Psychologique")

zone_choice = input("Votre choix (1-5) : ").strip()

zone_map = {
    "1": "head",
    "2": "abdomen",
    "3": "chest",
    "4": "limbs",
    "5": "psycho"
}

current_zone = zone_map.get(zone_choice, "head")
subzone = None

# Sous-zone
if current_zone in ["head", "limbs"]:
    print(f"\nSous-zone pour {current_zone.upper()} ?")

    if current_zone == "head":
        print("1 = Œil    2 = Oreille    3 = Lèvres")
        sub_map = {"1": "eye", "2": "ear", "3": "lips"}
    else:
        print("1 = Bras    2 = Jambes")
        sub_map = {"1": "arms", "2": "legs"}

    sub_choice = input("Sous-zone (Entrée pour ignorer) : ").strip()
    subzone = sub_map.get(sub_choice)

print(f"\n✅ Zone → {current_zone.upper()} {subzone or ''}\n")

# ===================== PHASE 1 =====================
print("Phase 1 → Symptômes de la zone")

zone_syms = selector.get_zone_symptoms(current_zone, subzone)

for i, sym in enumerate(zone_syms[:8]):
    question = generate_question(sym, current_zone)

    print(f"\n🧠 Symptom detected: {sym}")
    ans = input(f"Q{i+1}: {question} (1=Oui / 0=Non) : ").strip()

    selector.add_symptom(sym, 1 if ans == "1" else 0)

# ===================== PHASE 2 =====================
print("\nPhase 2 → Suggestions intelligentes (stop pour arrêter)")

while len(selector.known) < 25:

    suggestions = selector.suggest_next_symptoms(current_zone, subzone, n=5)

    print(f"\n({len(selector.known)}/25 symptômes)")

    for i, s in enumerate(suggestions, 1):
        question = generate_question(s, current_zone)

        print(f"\n🧠 Suggested symptom: {s}")
        ans = input(f"{i}. {question} (1=Oui / 0=Non / stop) : ").strip().lower()
        if ans == "stop":
            break

        selector.add_symptom(s, 1 if ans == "1" else 0)
    else:
        continue

    break

# ===================== FINAL =====================
vector = selector.get_final_vector()
X_test = pd.DataFrame([vector], columns=selector.symptom_cols)

print(f"\n✅ Symptômes collectés : {len(selector.known)}")

# ===================== MODELS =====================
print("\n🔄 Chargement modèles...")

group_model = CatBoostClassifier()
group_model.load_model(GROUP_MODEL_PATH)

specialized_models = {}
for grp, path in SPECIALIZED_MODELS_PATH.items():
    if os.path.exists(path):
        model = CatBoostClassifier()
        model.load_model(path)
        specialized_models[grp] = model

# ===================== PRÉDICTION =====================
print("\n🔮 Prédiction en cours...")

group_pred = group_model.predict(X_test)[0]
group_pred = group_pred.item() if hasattr(group_pred, 'item') else str(group_pred)
print(f"   Groupe prédit : {group_pred}")

special_model = specialized_models.get(group_pred)
if not special_model:
    print(f"⚠️ Modèle spécialisé '{group_pred}' non trouvé. Utilisation du premier disponible.")
    special_model = list(specialized_models.values())[0]

proba = special_model.predict_proba(X_test)[0]
classes = special_model.classes_

# Top 5
top5_idx = np.argsort(proba)[-5:][::-1]
top5_diseases = classes[top5_idx]
top5_probs = proba[top5_idx]

# ===================== RAPPORT MÉDICAL =====================
report_text = f"""
══════════════════════════════════════════════════════════════════════════════
                  RAPPORT MÉDICAL PRÉLIMINAIRE
                  Plateforme d’Orientation Intelligente
══════════════════════════════════════════════════════════════════════════════

Patient          : Test PFA
Date             : {pd.Timestamp.now().strftime('%d/%m/%Y %H:%M')}
Zone principale  : {current_zone.upper()} {subzone or ''}
Symptômes saisis : {len(selector.known)} / 328

══════════════════════════════════════════════════════════════════════════════
RÉSULTATS DE L’IA
══════════════════════════════════════════════════════════════════════════════

1. Orientation de groupe : {group_pred.upper()}

2. Maladies les plus probables :

"""

for i, (disease, prob) in enumerate(zip(top5_diseases, top5_probs), 1):
    report_text += f"   {i}. {disease:<40} → {prob*100:6.2f}%\n"

report_text += """
══════════════════════════════════════════════════════════════════════════════
Conseil : Ce rapport est une orientation préliminaire générée par intelligence artificielle.
          Il ne remplace en aucun cas une consultation médicale.
══════════════════════════════════════════════════════════════════════════════
"""

print(report_text)

# ===================== SAUVEGARDE =====================
report_path = os.path.join(REPORT_DIR, f"rapport_medical_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.txt")
with open(report_path, "w", encoding="utf-8") as f:
    f.write(report_text)

np.save(os.path.join(REPORT_DIR, "vector_final_test.npy"), vector)

print(f"\n✅ Rapport sauvegardé → {report_path}")
print(f"✅ Vecteur sauvegardé → {REPORT_DIR}\\vector_final_test.npy")
print("\n🎉 TEST FINAL TERMINÉ AVEC SUCCÈS !")