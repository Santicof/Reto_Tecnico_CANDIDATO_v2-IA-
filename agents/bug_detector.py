"""
Bug Detector Agent — flujo en 3 pasos.

Paso 1 (LLM): detecta bugs y los describe en JSON estructurado.
Paso 2 (LLM): genera el archivo completo corregido con todos los bugs resueltos.
Paso 3 (determinístico): valida el archivo corregido con ruff (linter).

El loop agéntico es: detectar → generar fix completo → validar → reportar.
"""

import json
import hashlib
from dataclasses import dataclass, asdict
from pydantic import BaseModel, field_validator
from config import client, MODEL, MODEL_FAST
from agents.base_agent import BaseAgent
from tools.file_reader import read_file
from tools.linter import run_linter_on_code
from tools.test_runner import validate_fix_with_tests

_analysis_cache: dict[str, dict] = {}


# --- Pydantic schema: garantiza output del LLM siempre válido ---

class BugItem(BaseModel):
    id: str
    line: int | None = None
    category: str = "UNKNOWN"
    severity: str = "MEDIUM"
    description: str
    proposed_fix: str

    @field_validator("severity")
    @classmethod
    def validate_severity(cls, v: str) -> str:
        valid = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
        return v.upper() if v.upper() in valid else "MEDIUM"

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        valid = {"SECURITY", "LOGIC", "VALIDATION", "ERROR_HANDLING"}
        return v.upper() if v.upper() in valid else "LOGIC"


class DetectionResult(BaseModel):
    bugs: list[BugItem] = []
    summary: str = ""

DETECT_PROMPT = """Eres un agente experto en detección de bugs en código Python para aplicaciones e-commerce.

Analizá el código y retorná ÚNICAMENTE este JSON (sin texto adicional, sin markdown):
{
  "bugs": [
    {
      "id": "BUG-1",
      "line": 42,
      "category": "SECURITY",
      "severity": "HIGH",
      "description": "descripción clara del problema",
      "proposed_fix": "qué hay que cambiar y por qué"
    }
  ],
  "summary": "resumen breve"
}

Categorías: SECURITY | LOGIC | VALIDATION | ERROR_HANDLING
Severity: LOW | MEDIUM | HIGH | CRITICAL
Solo bugs reales (lógica, seguridad, comportamiento). No estilo."""

FIX_PROMPT = """Sos un desarrollador Python senior practicando TDD. Se encontraron los siguientes bugs:

{bugs_list}

{test_context}

Retorná ÚNICAMENTE el código Python completo del archivo corregido.
Los fixes DEBEN hacer pasar los tests que actualmente fallan.
Sin explicaciones, sin markdown, solo el código Python."""


@dataclass
class BugReport:
    id: str
    line: int | None
    category: str
    severity: str
    description: str
    proposed_fix: str
    validation_status: str  # PASSED | FAILED | NOT_VALIDATED
    linter_issues: list


class BugDetectorAgent(BaseAgent):
    """
    Agente que detecta bugs en Python con validación programática de fixes.

    Flujo:
      1. LLM detecta bugs y los describe en JSON
      2. LLM genera el archivo completo corregido (todos los bugs juntos)
      3. Validamos el archivo corregido con ruff (determinístico)
    """

    def run(self, context: dict) -> dict:
        """
        context debe contener:
          - file_path (str): ruta al archivo a analizar
          ó
          - code (str): código fuente directo + filename (str)
        """
        if "file_path" in context:
            file_data = read_file(context["file_path"])
            code = file_data["content"]
            filename = context["file_path"]
        else:
            code = context["code"]
            filename = context.get("filename", "unknown.py")

        # Cache: mismo contenido = mismo resultado, sin llamada LLM
        cache_key = hashlib.md5(f"{filename}:{code}".encode()).hexdigest()
        if cache_key in _analysis_cache:
            print("      (resultado desde cache)")
            return _analysis_cache[cache_key]

        # Paso 1: LLM detecta bugs
        raw = self._detect(code, filename)
        bugs_raw = raw.get("bugs", [])

        if not bugs_raw:
            return {
                "agent": "bug_detector",
                "file": filename,
                "bugs": [],
                "bug_count": 0,
                "critical_count": 0,
                "fixed_code": None,
                "validation_status": "NOT_VALIDATED",
                "summary": raw.get("summary", "No se encontraron bugs."),
            }

        # Paso 2: LLM genera archivo completo corregido
        fixed_code = self._generate_fix(code, filename, bugs_raw)

        if not fixed_code:
            return {
                "agent": "bug_detector",
                "file": filename,
                "bugs": [{"id": b.get("id"), "severity": b.get("severity"),
                          "category": b.get("category"), "description": b.get("description"),
                          "proposed_fix": b.get("proposed_fix"), "line": b.get("line"),
                          "validation_status": "NOT_VALIDATED", "linter_issues": []}
                         for b in bugs_raw],
                "bug_count": len(bugs_raw),
                "critical_count": sum(1 for b in bugs_raw if b.get("severity") in ("HIGH", "CRITICAL")),
                "fixed_code": None,
                "validation_status": "NOT_VALIDATED",
                "validation_detail": {},
                "summary": raw.get("summary", ""),
            }

        # Paso 3: validar el fix
        # Usamos tests scoped al módulo (más preciso) o sintaxis si no hay tests
        has_tests = self._has_tests(filename)
        if has_tests:
            test_path = self._get_test_path(filename)
            validation = validate_fix_with_tests(filename, fixed_code, test_path=test_path)
        else:
            lint = run_linter_on_code(fixed_code, filename)
            validation = {
                "syntax_valid": lint["issue_count"] == 0 or all(
                    i.get("code", "").startswith(("E9", "F7", "F8")) is False
                    for i in lint["issues"]
                ),
                "validation_status": "PASSED" if lint["passed"] else "NEEDS_REVIEW",
                "reason": f"Sintaxis válida. {lint['issue_count']} observaciones de estilo."
                          if not lint["passed"] else "Fix válido sin observaciones.",
                "before": {},
                "after": {},
            }

        overall_validation = validation.get("validation_status", "NOT_VALIDATED")

        bugs = [
            BugReport(
                id=b.get("id", f"BUG-{i+1}"),
                line=b.get("line"),
                category=b.get("category", "UNKNOWN"),
                severity=b.get("severity", "MEDIUM"),
                description=b.get("description", ""),
                proposed_fix=b.get("proposed_fix", ""),
                validation_status=overall_validation,
                linter_issues=[],
            )
            for i, b in enumerate(bugs_raw)
        ]

        result = {
            "agent": "bug_detector",
            "file": filename,
            "bugs": [asdict(b) for b in bugs],
            "bug_count": len(bugs),
            "critical_count": sum(1 for b in bugs if b.severity in ("HIGH", "CRITICAL")),
            "fixed_code": fixed_code,
            "validation_status": overall_validation,
            "validation_detail": validation,
            "summary": raw.get("summary", ""),
        }
        _analysis_cache[cache_key] = result
        return result

    def _detect(self, code: str, filename: str) -> dict:
        """Paso 1 — LLM detecta bugs. Pydantic valida y normaliza el output."""
        for model in [MODEL, MODEL_FAST]:
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": DETECT_PROMPT},
                        {"role": "user", "content": f"Archivo: `{filename}`\n\n```python\n{code}\n```"},
                    ],
                    max_tokens=2048,
                    temperature=0,
                    response_format={"type": "json_object"},
                )
                content = response.choices[0].message.content or "{}"
                try:
                    raw = json.loads(content)
                    # Pydantic valida y normaliza — nunca crashea por output malformado
                    result = DetectionResult.model_validate(raw)
                    return result.model_dump()
                except Exception:
                    return {"bugs": [], "summary": content[:200]}
            except Exception as e:
                if "rate_limit" in str(e).lower() and model != MODEL_FAST:
                    print(f"      Rate limit en {model}, usando fallback {MODEL_FAST}...")
                    continue
                raise
        return {"bugs": [], "summary": "Rate limit alcanzado en todos los modelos."}

    def _generate_fix(self, original_code: str, filename: str, bugs: list) -> str | None:
        """Paso 2 — LLM genera archivo completo con todos los bugs corregidos.
        Incluye los tests asociados en el prompt para que el fix los haga pasar."""
        bugs_list = "\n".join(
            f"- {b.get('id', 'BUG')}: {b.get('description', '')} (línea {b.get('line', '?')})"
            for b in bugs
        )
        test_content = self._get_test_content(filename)
        test_context = (
            f"Tests que deben pasar después del fix (actualmente algunos fallan):\n```python\n{test_content}\n```"
            if test_content else ""
        )
        prompt = FIX_PROMPT.format(bugs_list=bugs_list, test_context=test_context)

        for model in [MODEL, MODEL_FAST]:
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": prompt},
                        {"role": "user", "content": f"Archivo original `{filename}`:\n\n```python\n{original_code}\n```"},
                    ],
                    max_tokens=3000,
                    temperature=0,
                )
                content = response.choices[0].message.content or ""
                if "```python" in content:
                    content = content.split("```python", 1)[1].split("```")[0]
                elif "```" in content:
                    content = content.split("```", 1)[1].split("```")[0]
                return content.strip()
            except Exception as e:
                if "rate_limit" in str(e).lower() and model != MODEL_FAST:
                    print(f"      Rate limit en {model}, usando fallback {MODEL_FAST}...")
                    continue
                raise
        return None

    def _has_tests(self, filename: str) -> bool:
        import os
        basename = os.path.basename(filename).replace(".py", "")
        return any(os.path.exists(p) for p in [f"tests/test_{basename}.py", f"tests/{basename}_test.py"])

    def _get_test_path(self, filename: str) -> str:
        """Retorna la ruta del archivo de tests específico del módulo."""
        import os
        basename = os.path.basename(filename).replace(".py", "")
        for path in [f"tests/test_{basename}.py", f"tests/{basename}_test.py"]:
            if os.path.exists(path):
                return path
        return "tests/"

    def _get_test_content(self, filename: str) -> str | None:
        import os
        basename = os.path.basename(filename).replace(".py", "")
        for path in [f"tests/test_{basename}.py", f"tests/{basename}_test.py"]:
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    return f.read()
        return None
