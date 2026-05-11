import numpy as np
import pickle
import os
import faiss
from .config_pro import PRIMARY_ZONES, SUBZONES, MAX_QUESTIONS_ZONE, MAX_QUESTIONS_ADDITIONAL, MAX_TOTAL_SYMPTOMS
import logging
from .PatientKNN import PatientKNN

logging.basicConfig(level=logging.INFO, format='%(levelname)s:%(message)s')


class IntelligentSymptomSelector:
    def __init__(self):
        os.makedirs("symp_models", exist_ok=True)

        self.zone_mapping = pickle.load(open("symp_models/zone_mapping.pkl", "rb"))
        self.phi = np.load("symp_models/phi_matrix.npy")
        self.cond_prob = np.load("symp_models/cond_prob_matrix.npy")
        self.symptom_cols = pickle.load(open("symp_models/symptom_cols.pkl", "rb"))
        self.symptom_idx = {sym: i for i, sym in enumerate(self.symptom_cols)}

        q_path = "symp_models/symptom_natural_questions.pkl"
        if os.path.exists(q_path):
            self.natural_questions = pickle.load(open(q_path, "rb"))
            logging.info(f"✅ {len(self.natural_questions)} questions naturelles chargées")
        else:
            self.natural_questions = {}
            logging.warning("⚠️ Fichier symptom_natural_questions.pkl manquant")

        self.knn = PatientKNN()
        self.knn.index = faiss.read_index("symp_models/patient_knn.index")
        self.knn.symptom_cols = self.symptom_cols
        self.knn.X = None

        self.known = {}

    def get_display_text(self, symptom: str) -> str:
        return self.natural_questions.get(symptom, symptom)

    def add_symptom(self, symptom: str, value: int):
        if symptom in self.symptom_idx:
            self.known[symptom] = int(value)

    def reset(self):
        self.known = {}

    def get_zone_symptoms(self, zone: str, subzone: str = None) -> list:
        """Retourne les symptômes appartenant à la zone (ou sous-zone)."""
        target = subzone if subzone else zone
        return [s for s, z in self.zone_mapping.items() if z == target]

    # ─────────────────────────────────────────────────────────────
    # CORRECTION PRINCIPALE : filtre de zone appliqué aux candidats
    # ─────────────────────────────────────────────────────────────
    def get_zone_symptom_set(self, zone: str, subzone: str = None) -> set:
        """Retourne l'ensemble des symptômes autorisés pour cette zone/sous-zone."""
        # Sous-zone définie → on se limite à la sous-zone
        if subzone:
            return {s for s, z in self.zone_mapping.items() if z == subzone}

        # Pas de sous-zone → on prend la zone principale + toutes ses sous-zones
        allowed = {s for s, z in self.zone_mapping.items() if z == zone}

        # On inclut aussi les sous-zones rattachées à cette zone principale
        # (ex : "limbs" → "arms" + "legs")
        for sym, z in self.zone_mapping.items():
            # Si la zone de ce symptôme commence par la zone principale,
            # on l'inclut (couvre le cas où zone_mapping stocke "limbs_legs", etc.)
            if z.startswith(zone):
                allowed.add(sym)

        return allowed

    def suggest_next_symptoms(self, current_zone: str, subzone: str = None, n: int = 6) -> list:
        """
        Suggestions intelligentes FILTRÉES par zone/sous-zone.
        Reproduit exactement le comportement de test_final.py :
        les symptômes suggérés appartiennent toujours à la zone choisie.
        """
        if len(self.known) == 0:
            return self.get_zone_symptoms(current_zone, subzone)[:n]

        # Ensemble des symptômes autorisés pour cette zone
        zone_symptom_set = self.get_zone_symptom_set(current_zone, subzone)

        # Calcul des scores
        positive_idx = [
            self.symptom_idx[s]
            for s, v in self.known.items()
            if v == 1 and s in self.symptom_idx
        ]

        phi_scores = (
            self.phi[positive_idx].mean(axis=0)
            if positive_idx
            else np.zeros(len(self.symptom_cols))
        )
        cond_scores = (
            self.cond_prob[positive_idx].mean(axis=0)
            if positive_idx
            else np.zeros(len(self.symptom_cols))
        )

        partial_vec = np.zeros(len(self.symptom_cols))
        mask = np.zeros(len(self.symptom_cols), dtype=bool)
        for s, val in self.known.items():
            if s in self.symptom_idx:
                idx = self.symptom_idx[s]
                partial_vec[idx] = val
                mask[idx] = True

        similar_idx, _ = self.knn.find_similar(partial_vec, mask)
        knn_scores = (
            self.knn.X[similar_idx].mean(axis=0)
            if self.knn.X is not None
            else np.zeros(len(self.symptom_cols))
        )

        final_score = 0.4 * phi_scores + 0.4 * cond_scores + 0.2 * knn_scores

        # ── FILTRE : on ne garde que les symptômes de la zone ──
        candidates = [
            (self.symptom_cols[i], final_score[i])
            for i in range(len(self.symptom_cols))
            if self.symptom_cols[i] not in self.known          # pas déjà connu
            and self.symptom_cols[i] in zone_symptom_set       # ← filtre zone
        ]

        candidates.sort(key=lambda x: x[1], reverse=True)
        return [c[0] for c in candidates[:n]]

    def get_final_vector(self) -> np.ndarray:
        vector = np.zeros(len(self.symptom_cols))
        for sym, val in self.known.items():
            if sym in self.symptom_idx:
                vector[self.symptom_idx[sym]] = val
        return vector