# app/services/symptom_selector_service.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ..core.intelligent_symptom_selector import IntelligentSymptomSelector

# Instance unique chargée au démarrage
selector = IntelligentSymptomSelector()

def get_selector():
    """Retourne l'instance du sélecteur intelligent"""
    return selector