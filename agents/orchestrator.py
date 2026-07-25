"""
Orchestrator — coordina el pipeline de agentes.

Pipeline determinístico:
  1. BugDetectorAgent  → analiza el código, detecta bugs, valida fix
  2. GateAgent         → usa el reporte del paso 1 para decidir go/no-go

El contexto se acumula entre pasos: cada agente recibe los resultados del anterior.
"""

import time
import hashlib
from agents.bug_detector import BugDetectorAgent
from agents.gate_agent import GateAgent

_pipeline_cache: dict[str, dict] = {}


class Orchestrator:
    """
    Coordina BugDetectorAgent → GateAgent pasando contexto acumulado.
    Diseño intencional sin framework externo: más auditable y sin dependencias extra.
    """

    def __init__(self):
        self.bug_detector = BugDetectorAgent()
        self.gate = GateAgent()

    def run(self, file_path: str) -> dict:
        """
        Ejecuta el pipeline completo sobre un archivo.
        Resultados en cache (mismo contenido) se retornan instantáneamente.
        """
        # Cache key basado en contenido del archivo, no solo nombre
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            cache_key = hashlib.md5(f"{file_path}:{content}".encode()).hexdigest()
        except FileNotFoundError:
            raise

        if cache_key in _pipeline_cache:
            cached = _pipeline_cache[cache_key]
            print(f"[cache] Resultado desde cache ({cached['elapsed_seconds']}s en análisis original)")
            return cached

        started_at = time.time()
        context = {}

        # Paso 1 — Bug Detector
        print(f"[1/2] BugDetectorAgent analizando {file_path}...")
        bug_result = self.bug_detector.run({"file_path": file_path})
        context["bug_detector_result"] = bug_result
        elapsed_detect = round(time.time() - started_at, 2)
        print(f"      {bug_result['bug_count']} bugs encontrados ({elapsed_detect}s)")

        # Paso 2 — Gate
        print("[2/2] GateAgent evaluando...")
        gate_result = self.gate.run(context)
        elapsed_total = round(time.time() - started_at, 2)
        print(f"      Decision: {gate_result['decision']} ({elapsed_total}s total)")

        result = {
            "file": file_path,
            "pipeline": ["bug_detector", "gate"],
            "bug_detector": bug_result,
            "gate": gate_result,
            "ready_to_merge": gate_result["ready_to_merge"],
            "elapsed_seconds": elapsed_total,
        }
        _pipeline_cache[cache_key] = result
        return result
