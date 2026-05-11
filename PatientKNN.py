import faiss
import numpy as np
import pandas as pd
import pickle
import os
from .config_pro import DATA_PATH
import logging

class PatientKNN:
    def __init__(self, n_vectors=100000):  # on peut sampler si trop lent
        self.index = None
        self.X = None
        self.symptom_cols = None

    def build_index(self):
        os.makedirs("symp_models", exist_ok=True)
        self.symptom_cols = pickle.load(open("symp_models/symptom_cols.pkl", "rb"))
        
        # Charger seulement 100 000 lignes max pour réduire la mémoire
        self.X = pd.read_csv(DATA_PATH, usecols=self.symptom_cols, nrows=100000).values.astype(np.float32)

        # Normalisation pour cosine similarity
        norms = np.linalg.norm(self.X, axis=1, keepdims=True) + 1e-8
        self.X = self.X / norms

        dim = self.X.shape[1]
        
        # Index compressé beaucoup plus léger : IVF + Product Quantization
        nlist = 100
        quantizer = faiss.IndexFlatIP(dim)
        self.index = faiss.IndexIVFPQ(quantizer, dim, nlist, 8, 8)  # PQ8x8 = très économe en mémoire
        self.index.train(self.X)
        self.index.add(self.X)
        
        faiss.write_index(self.index, "symp_models/patient_knn.index")
        logging.info(f"✅ FAISS index compressé construit avec {self.X.shape[0]} patients (mémoire réduite).")

    def find_similar(self, partial_vector: np.ndarray, known_mask: np.ndarray, k=150):
        """Similarité uniquement sur les symptômes connus (masked)."""
        # Mask le vecteur requête
        query = partial_vector.copy()
        query[~known_mask] = 0
        query = query / (np.linalg.norm(query) + 1e-8)

        distances, indices = self.index.search(query.reshape(1, -1), k)
        return indices[0], distances[0]

if __name__ == "__main__":
    knn = PatientKNN()
    knn.build_index()