from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers.questionnaire import router as questionnaire_router
from .routers.prediction import router as prediction_router

app = FastAPI(title="Medical AI Service", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(questionnaire_router, prefix="/api/questionnaire", tags=["Questionnaire"])
app.include_router(prediction_router, prefix="/api/prediction", tags=["Prediction"])

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "python-ai"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)