
# ==================== CONFIG ====================
DATA_PATH = r"C:\Users\chaie\Downloads\df.csv"        # votre fichier 189k lignes
SYMPTOM_COLS = None                               # sera rempli automatiquement (300 colonnes)

# Zones + sous-zones (descriptions très précises en anglais)
ZONE_DESCRIPTIONS = {
    "head": "head symptoms, skull, face, headache, vertigo, dizziness, cranial",
    "eye": "eye symptoms, vision problems, ocular pain, blurred vision, redness, tearing",
    "ear": "ear symptoms, hearing loss, tinnitus, ear pain, otitis, vertigo",
    "lips": "lip symptoms, mouth, oral lesions, swelling lips, cheilitis",
    "abdomen": "abdominal symptoms, stomach pain, digestive issues, bloating, nausea, diarrhea",
    "chest": "chest symptoms, thoracic pain, respiratory, cough, shortness of breath, palpitations",
    "limbs": "limb symptoms, arms legs, musculoskeletal, joint pain, weakness",
    "arms": "arm symptoms, upper limb, shoulder, elbow, wrist pain",
    "legs": "leg symptoms, lower limb, hip, knee, ankle, walking difficulty",
    "psycho": "psychological symptoms, anxiety, depression, insomnia, confusion, irritability"
}

PRIMARY_ZONES = ["head", "abdomen", "chest", "limbs", "psycho"]
SUBZONES = {
    "head": ["eye", "ear", "lips"],
    "limbs": ["arms", "legs"]
}

MODEL_NAME = "sentence-transformers/embeddinggemma-300m-medical"   # ou "neuml/pubmedbert-base-embeddings"

# Paramètres du questionnaire
MAX_QUESTIONS_ZONE = 8
MAX_QUESTIONS_ADDITIONAL = 6
MAX_TOTAL_SYMPTOMS = 25