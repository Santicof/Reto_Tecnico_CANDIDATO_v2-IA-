"""
Gate Agent — toma la decisión de si un cambio está listo para avanzar.

Recibe el output del Bug Detector Agent y decide:
  - go: el cambio puede avanzar a la siguiente etapa
  - no-go: hay blockers que deben resolverse primero

Criterios:
  - Cualquier bug CRITICAL o HIGH con validation FAILED → no-go
  - Más de 3 bugs de cualquier tipo → no-go
  - Solo bugs LOW/MEDIUM con fixes validados → go con observaciones
"""

import json
from config import client, MODEL, MODEL_FAST
from agents.base_agent import BaseAgent

GATE_PROMPT = """Eres un agente de quality gate para un equipo de desarrollo e-commerce.

Recibís el reporte de análisis de bugs de un archivo y debés decidir si el cambio puede avanzar.

Criterios de decisión:
- BLOCK (no-go): si hay bugs CRITICAL o HIGH sin fix validado
- BLOCK (no-go): si hay más de 3 bugs en total
- WARN (go con observaciones): si hay bugs MEDIUM/LOW con fixes validados
- APPROVE (go): si no hay bugs o todos son LOW con fixes validados

Respondé ÚNICAMENTE con este JSON (sin texto adicional):
{
  "decision": "APPROVE",
  "reason": "explicación concisa en 1-2 oraciones",
  "blockers": [],
  "observations": ["observación menor si aplica"],
  "confidence": 0.95
}

IMPORTANTE: confidence debe ser un número entre 0.0 y 1.0 que refleje tu certeza en la decisión."""


class GateAgent(BaseAgent):
    """
    Agente que evalúa el reporte del Bug Detector y emite una decisión de gate.
    Recibe el output de BugDetectorAgent y retorna go/no-go con justificación.
    """

    def run(self, context: dict) -> dict:
        """
        context debe contener:
          - bug_detector_result (dict): output completo del BugDetectorAgent
        """
        bug_result = context.get("bug_detector_result", {})

        bugs = bug_result.get("bugs", [])
        bug_count = bug_result.get("bug_count", 0)
        validation_status = bug_result.get("validation_status", "NOT_VALIDATED")
        filename = bug_result.get("file", "unknown")
        summary = bug_result.get("summary", "")

        # Aplicamos reglas determinísticas antes de llamar al LLM
        # (si son reglas claras, no hace falta un LLM para decidirlas)
        hard_block = self._check_hard_rules(bugs, bug_count)

        # LLM contextualiza la decisión y agrega razonamiento
        llm_decision = self._evaluate(bugs, bug_count, validation_status, summary, filename)

        # Las reglas duras sobreescriben la decisión del LLM
        if hard_block:
            llm_decision["decision"] = "BLOCK"
            # Deduplicar manteniendo orden: reglas duras primero
            seen = set()
            merged = []
            for b in hard_block + llm_decision.get("blockers", []):
                if b not in seen:
                    seen.add(b)
                    merged.append(b)
            llm_decision["blockers"] = merged

        return {
            "agent": "gate",
            "file": filename,
            "decision": llm_decision.get("decision", "BLOCK"),
            "reason": llm_decision.get("reason", ""),
            "blockers": llm_decision.get("blockers", []),
            "observations": llm_decision.get("observations", []),
            "confidence": llm_decision.get("confidence", 1.0),
            "ready_to_merge": llm_decision.get("decision") == "APPROVE",
        }

    def _check_hard_rules(self, bugs: list, bug_count: int) -> list:
        """Reglas determinísticas que siempre bloquean, sin LLM."""
        blockers = []
        # Bugs HIGH/CRITICAL sin fix confirmado como PASSED bloquean siempre
        unvalidated_statuses = ("FAILED", "NOT_VALIDATED", "NEEDS_REVIEW")
        for bug in bugs:
            if bug.get("severity") in ("HIGH", "CRITICAL") and bug.get("validation_status") in unvalidated_statuses:
                blockers.append(bug.get("id", "BUG-?"))
        if bug_count > 3:
            blockers.append("RULE:too-many-bugs")
        return blockers

    def _evaluate(self, bugs: list, bug_count: int, validation_status: str, summary: str, filename: str) -> dict:
        """LLM contextualiza la decisión con razonamiento."""
        bugs_summary = json.dumps(
            [{"id": b.get("id"), "severity": b.get("severity"),
              "category": b.get("category"), "validation": b.get("validation_status")}
             for b in bugs],
            indent=2,
        )

        user_msg = (
            f"Archivo analizado: {filename}\n"
            f"Total de bugs: {bug_count}\n"
            f"Estado de validación del fix: {validation_status}\n"
            f"Resumen: {summary}\n\n"
            f"Bugs encontrados:\n{bugs_summary}"
        )

        for model in [MODEL, MODEL_FAST]:
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": GATE_PROMPT},
                        {"role": "user", "content": user_msg},
                    ],
                    max_tokens=512,
                    temperature=0,
                    response_format={"type": "json_object"},
                )
                content = response.choices[0].message.content or ""
                try:
                    start = content.find("{")
                    end = content.rfind("}") + 1
                    return json.loads(content[start:end]) if start != -1 else {}
                except json.JSONDecodeError:
                    return {"decision": "BLOCK", "reason": content[:200], "blockers": [], "observations": [], "confidence": 0.5}
            except Exception as e:
                if "rate_limit" in str(e).lower() and model != MODEL_FAST:
                    continue
                raise
        return {"decision": "BLOCK", "reason": "Rate limit alcanzado.", "blockers": ["RATE_LIMIT"], "observations": [], "confidence": 0.5}
