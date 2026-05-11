import numpy as np
import pandas as pd
import pickle
from scipy.sparse import csr_matrix
from .config_pro import DATA_PATH
import logging

logging.basicConfig(level=logging.INFO)

def build_cooccurrence_matrices():
    """Meilleure méthode : Phi + Conditional Prob + Sparse."""
    df = pd.read_csv(DATA_PATH)
    symptom_cols = [c for c in df.columns if c not in ['diseases', 'diseases_clean']]
    X = df[symptom_cols].values.astype(np.float32)  # 189k x 300

    logging.info("Computing Phi matrix (Pearson on binary = Phi)...")
    phi_matrix = np.corrcoef(X.T)  # très rapide

    logging.info("Computing conditional probability P(j|i=1)...")
    # Nombre de patients avec sym_i = 1
    counts_i = X.sum(axis=0)
    cooc = X.T @ X  # matrice de co-occurrence brute
    cond_prob = np.zeros_like(cooc, dtype=np.float32)
    for i in range(len(symptom_cols)):
        if counts_i[i] > 0:
            cond_prob[i] = cooc[i] / counts_i[i]

    # Sauvegarde
    np.save("symp_models/phi_matrix.npy", phi_matrix)
    np.save("symp_models/cond_prob_matrix.npy", cond_prob)
    with open("symp_models/symptom_cols.pkl", "wb") as f:
        pickle.dump(symptom_cols, f)

    logging.info("✅ Co-occurrence matrices saved (Phi + Conditional Prob).")
    return symptom_cols

if __name__ == "__main__":
    build_cooccurrence_matrices()