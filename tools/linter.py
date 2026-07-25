"""
Tool: linter usando ruff.
Retorna lista de issues encontrados en el archivo dado.
"""

import subprocess
import json
import sys


def run_linter(file_path: str) -> dict:
    """Corre ruff sobre el archivo y retorna los issues encontrados."""
    result = subprocess.run(
        [sys.executable, "-m", "ruff", "check", file_path, "--output-format=json"],
        capture_output=True,
        text=True,
    )

    issues = []
    if result.stdout.strip():
        try:
            raw = json.loads(result.stdout)
            for item in raw:
                issues.append({
                    "line": item.get("location", {}).get("row"),
                    "col": item.get("location", {}).get("column"),
                    "code": item.get("code"),
                    "message": item.get("message"),
                    "fix_available": item.get("fix") is not None,
                })
        except json.JSONDecodeError:
            pass

    return {
        "file": file_path,
        "issue_count": len(issues),
        "issues": issues,
        "passed": len(issues) == 0,
    }


def run_linter_on_code(code: str, filename: str = "temp_check.py") -> dict:
    """Corre ruff sobre un string de código (escribe archivo temporal)."""
    import tempfile
    import os

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(code)
        tmp_path = tmp.name

    try:
        result = run_linter(tmp_path)
        result["file"] = filename
        return result
    finally:
        os.unlink(tmp_path)
