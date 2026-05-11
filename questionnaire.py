# ============================================================
# app/routers/questionnaire.py
# ============================================================

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from ..core.intelligent_symptom_selector import IntelligentSymptomSelector
from ..core.generate_questions import generate_question   # ← Import important

router = APIRouter()


class SuggestRequest(BaseModel):
    zone: str
    subzone: Optional[str] = None
    known_symptoms: Dict[str, int] = Field(default_factory=dict)


class SuggestResponse(BaseModel):
    suggestions: List[str]
    total_known: int
    phase: int  # utile pour déboguer côté frontend


@router.post("/suggest", response_model=SuggestResponse)
async def suggest_symptoms(request: SuggestRequest):
    """
    Phase 1 (known_symptoms vide)  → get_zone_symptoms()  → 8 symptômes de la zone
    Phase 2 (known_symptoms rempli) → suggest_next_symptoms() filtrés par zone → 5 symptômes
    """
    try:
        # ── zone/subzone normalisées EN PREMIER ──────────────────────────
        zone = request.zone.strip().lower()
        subzone = request.subzone.strip().lower() if request.subzone else None

        selector = IntelligentSymptomSelector()

        # Reconstruction de l'état (après avoir fixé zone/subzone)
        for symptom, value in request.known_symptoms.items():
            selector.add_symptom(symptom, value)

        # ── PHASE 1 : aucun symptôme connu ──────────────────────────────
        if len(selector.known) == 0:
            suggestions = selector.get_zone_symptoms(zone, subzone)[:8]
            phase = 1

        # ── PHASE 2 : suggestions intelligentes filtrées par zone ────────
        else:
            suggestions = selector.suggest_next_symptoms(
                current_zone=zone,
                subzone=subzone,
                n=5,
            )
            phase = 2

        return {
            "suggestions": suggestions,
            "total_known": len(selector.known),
            "phase": phase,
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur suggestion : {str(e)}",
        )
        
        
# ================== NOUVEL ENDPOINT ==================
class QuestionRequest(BaseModel):
    symptom: str
    zone: Optional[str] = None

class QuestionResponse(BaseModel):
    symptom: str
    question: str

@router.post("/generate_question", response_model=QuestionResponse)
async def generate_patient_question(request: QuestionRequest):
    """
    Génère une question naturelle via Grok API pour un symptôme donné
    """
    try:
        question = generate_question(
            symptom=request.symptom.strip().lower(),
            zone=request.zone.strip().lower() if request.zone else None
        )

        return {
            "symptom": request.symptom,
            "question": question
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la génération de la question : {str(e)}"
        )