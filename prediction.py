from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
import numpy as np
import os
from catboost import CatBoostClassifier
from ..core.intelligent_symptom_selector import IntelligentSymptomSelector

router = APIRouter()

# ===================== MODELS =====================
class PredictRequest(BaseModel):
    known_symptoms: Dict[str, int] = Field(default_factory=dict)

class DiseasePrediction(BaseModel):
    disease: str
    probability: float

class PredictResponse(BaseModel):
    group: str
    top_diseases: List[DiseasePrediction]

# ===================== PATHS =====================
BASE_PATH = r"C:\Users\chaie\PFA"

GROUP_MODEL_PATH = os.path.join(BASE_PATH, "models", "choix_group_model.cbm")

SPECIALIZED_MODELS_PATH = {
    "Frequent": os.path.join(BASE_PATH, "modelsV2", "frequent_model.cbm"),
    "Medium":   os.path.join(BASE_PATH, "modelsV2", "medium_model.cbm"),
    "Rare":     os.path.join(BASE_PATH, "modelsV2", "rare_model.cbm")
}

# ===================== LAZY LOADING =====================
# Modèles chargés à la première requête (évite le crash au démarrage dû aux 1.5 GB)
_group_model: Optional[CatBoostClassifier] = None
_specialized_models: Optional[Dict[str, CatBoostClassifier]] = None

def _get_models():
    global _group_model, _specialized_models
    if _group_model is None:
        _group_model = CatBoostClassifier()
        _group_model.load_model(GROUP_MODEL_PATH)
        _specialized_models = {}
        for grp, path in SPECIALIZED_MODELS_PATH.items():
            if os.path.exists(path):
                m = CatBoostClassifier()
                m.load_model(path)
                _specialized_models[grp] = m
    return _group_model, _specialized_models

# ===================== PREDICT =====================
@router.post("/predict", response_model=PredictResponse)
async def predict_disease(request: PredictRequest):
    try:
        group_model, specialized_models = _get_models()

        selector = IntelligentSymptomSelector()
        for sym, val in request.known_symptoms.items():
            selector.add_symptom(sym, val)

        vector = selector.get_final_vector()

        if sum(vector) == 0:
            raise Exception("Vecteur vide - aucun symptôme exploitable")

        vector = np.array(vector, dtype=np.float32).reshape(1, -1)

        group_pred = str(group_model.predict(vector)[0]).strip()
        if group_pred not in specialized_models:
            group_pred = list(specialized_models.keys())[0]

        model = specialized_models[group_pred]
        proba = model.predict_proba(vector)[0]
        classes = model.classes_
        top5_idx = np.argsort(proba)[-5:][::-1]

        return {
            "group": group_pred,
            "top_diseases": [
                {"disease": str(classes[i]), "probability": float(proba[i])}
                for i in top5_idx
            ]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
