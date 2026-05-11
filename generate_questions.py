# =====================================================
# generate_questions.py
# VERSION GROQ - identique à question_generator.py qui fonctionne dans cmd
# =====================================================

import os
from dotenv import load_dotenv
from groq import Groq

# ===================== LOAD ENV =====================
load_dotenv()

GROQ_API_KEY = os.getenv("XAI_API_KEY")  # ← votre clé gsk_ est ici

if not GROQ_API_KEY:
    raise ValueError("❌ GROQ_API_KEY non définie")

client = Groq(api_key=GROQ_API_KEY)

_question_cache = {}

def fallback_question(symptom: str) -> str:
    sym_clean = symptom.replace("_", " ").replace(" of ", " ").strip()
    return f"Ressentez-vous {sym_clean} ?"

def generate_question(symptom: str, zone: str = None) -> str:

    cache_key = f"{symptom}_{zone or 'general'}"
    if cache_key in _question_cache:
        return _question_cache[cache_key]

    prompt = f"""
Tu es un médecin généraliste expérimenté qui pose des questions aux patients de façon naturelle et professionnelle.

**Ta seule tâche** est de transformer le symptôme en UNE SEULE question en français.

Symptôme : {symptom}
Zone : {zone or "général"}

**Règles strictes que tu DOIS respecter :**
- Commence obligatoirement par "Ressentez-vous" ou "Avez-vous"
- Fais une vraie phrase complète et fluide (jamais juste "Ressentez-vous {symptom} ?")
- Utilise un langage simple, clair et humain
- Tu peux ajouter un synonyme ou une précision médicale courante
- Une seule phrase uniquement
- Termine toujours par " ?"
- Ne mets absolument rien d'autre dans ta réponse

Exemples attendus :
- shortness of breath → Ressentez-vous des difficultés à respirer ou une sensation d'oppression dans la poitrine ?
- irregular heartbeat → Ressentez-vous des palpitations ou un rythme cardiaque irrégulier ?
- sharp chest pain → Ressentez-vous une douleur aiguë dans la poitrine ?
- chest tightness → Ressentez-vous une sensation d'oppression ou de serrage dans la poitrine ?

Réponds **uniquement** avec la question, rien d'autre.
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # ← même modèle que question_generator.py
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=100
        )

        question = response.choices[0].message.content.strip().strip('"').strip()

        if not question.endswith("?"):
            question += " ?"

        if len(question) < 20:
            question = fallback_question(symptom)

    except Exception as e:
        print(f"⚠️ Erreur Groq: {e}")
        question = fallback_question(symptom)

    _question_cache[cache_key] = question
    return question