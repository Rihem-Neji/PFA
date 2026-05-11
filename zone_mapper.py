import numpy as np
import pickle
import os
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from config_pro import ZONE_DESCRIPTIONS, MODEL_NAME, DATA_PATH
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s:%(message)s')

class ZoneMapper:
    def __init__(self):
        self.model = SentenceTransformer(MODEL_NAME)
        self.symptom_to_zone = None

    def build_mapping(self, symptom_list: list[str]):
        # === CRÉATION AUTOMATIQUE DU DOSSIER ===
        os.makedirs("symp_models", exist_ok=True)
        logging.info(f"Building zone mapping for {len(symptom_list)} symptoms...")

        symptom_texts = [f"Symptom: {s}" for s in symptom_list]
        symptom_emb = self.model.encode(symptom_texts, batch_size=32, show_progress_bar=True)

        zone_texts = list(ZONE_DESCRIPTIONS.values())
        zone_embeddings = self.model.encode(zone_texts, batch_size=32)
        zone_names = list(ZONE_DESCRIPTIONS.keys())

        sim = cosine_similarity(symptom_emb, zone_embeddings)
        best_zone_idx = np.argmax(sim, axis=1)

        self.symptom_to_zone = {symptom_list[i]: zone_names[best_zone_idx[i]] 
                               for i in range(len(symptom_list))}

        # Détection multi-zone (comme "hand or finger pain")
        for i, sym in enumerate(symptom_list):
            strong_zones = [zone_names[j] for j in range(len(zone_names)) if sim[i, j] > 0.78]
            if len(strong_zones) > 1:
                logging.info(f"Multi-zone symptom: {sym} → {strong_zones}")

        # Sauvegarde
        with open("symp_models/zone_mapping.pkl", "wb") as f:
            pickle.dump(self.symptom_to_zone, f)
        logging.info("✅ Zone mapping saved successfully.")

if __name__ == "__main__":
    df = pd.read_csv(DATA_PATH, nrows=5)
    symptom_cols = [col for col in df.columns if col not in ['diseases','diseases_clean']]
    mapper = ZoneMapper()
    mapper.build_mapping(symptom_cols)