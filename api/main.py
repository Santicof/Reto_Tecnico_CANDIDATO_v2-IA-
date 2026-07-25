"""
API REST del sistema de agentes.

Endpoints:
    GET  /health         — estado del servicio
    POST /analyze        — analiza un archivo del codebase

Uso:
    uvicorn api.main:app --reload
    curl -X POST http://localhost:8000/analyze -H "Content-Type: application/json" -d "{\"file_path\":\"mini_ecommerce/cart.py\"}"
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os

app = FastAPI(
    title="E-commerce AI Agent System",
    description="Sistema de agentes que analiza código, detecta bugs y decide si un cambio está listo para avanzar.",
    version="1.0.0",
)

# Servir el frontend React
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def frontend():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


class AnalyzeRequest(BaseModel):
    file_path: str


class AnalyzeResponse(BaseModel):
    file: str
    ready_to_merge: bool
    elapsed_seconds: float
    bug_detector: dict
    gate: dict


@app.get("/health")
def health():
    """Verifica que el servicio está activo."""
    return {"status": "ok", "service": "e-commerce-ai-agents"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest):
    """
    Analiza un archivo del codebase con el pipeline completo.

    Pipeline:
        1. BugDetectorAgent — detecta bugs y valida el fix propuesto
        2. GateAgent — decide si el cambio puede avanzar

    Body:
        file_path: ruta relativa al archivo a analizar (ej: mini_ecommerce/cart.py)
    """
    from agents.orchestrator import Orchestrator

    if not os.path.exists(request.file_path):
        raise HTTPException(
            status_code=404,
            detail=f"Archivo no encontrado: {request.file_path}"
        )

    if not request.file_path.endswith(".py"):
        raise HTTPException(
            status_code=400,
            detail="Solo se soportan archivos Python (.py)"
        )

    orchestrator = Orchestrator()
    result = orchestrator.run(request.file_path)

    # Excluir fixed_code de la respuesta (puede ser muy largo)
    result["bug_detector"].pop("fixed_code", None)

    return result
