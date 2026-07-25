"""
Tool: runner de tests usando pytest + validación de sintaxis con py_compile.
Soporta validación antes/después de aplicar un fix para comparar resultados.
"""

import subprocess
import sys
import os
import py_compile
import tempfile


def run_tests(test_path: str = "tests/", extra_args: list[str] | None = None) -> dict:
    """Corre pytest y retorna resultado estructurado."""
    cmd = [sys.executable, "-m", "pytest", test_path, "-v", "--tb=short", "--no-header"]
    if extra_args:
        cmd.extend(extra_args)

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        cwd=os.getcwd(),
    )

    output = result.stdout + result.stderr
    passed = _parse_count(output, "passed")
    failed = _parse_count(output, "failed")
    errors = _parse_count(output, "error")

    return {
        "passed": passed,
        "failed": failed,
        "errors": errors,
        "total": passed + failed + errors,
        "all_passed": result.returncode == 0,
        "output": output,
        "return_code": result.returncode,
    }


def validate_fix_with_tests(original_file: str, fixed_code: str, test_path: str = "tests/") -> dict:
    """
    Valida un fix propuesto comparando resultados de tests antes y después.

    Flujo:
      1. Verifica sintaxis del fixed_code con py_compile
      2. Corre tests con el código ORIGINAL (baseline)
      3. Reemplaza temporalmente el archivo con el fix
      4. Corre tests con el FIXED code
      5. Restaura el archivo original
      6. Retorna comparación: mejora / sin cambio / regresión
    """
    # Paso 1: validar sintaxis
    syntax_ok, syntax_error = _check_syntax(fixed_code)
    if not syntax_ok:
        return {
            "syntax_valid": False,
            "syntax_error": syntax_error,
            "validation_status": "FAILED",
            "reason": f"El fix tiene error de sintaxis: {syntax_error}",
            "before": {},
            "after": {},
        }

    # Paso 2: baseline con código original (solo tests del módulo)
    before = run_tests(test_path)

    # Paso 3 y 4: aplicar fix temporalmente y correr tests
    original_content = _read_file(original_file)
    try:
        _write_file(original_file, fixed_code)
        after = run_tests(test_path)
    finally:
        # Paso 5: siempre restaurar el original
        _write_file(original_file, original_content)

    # Paso 6: comparar resultados
    improved = after["passed"] > before["passed"]
    regression = after["passed"] < before["passed"]

    if regression:
        status = "FAILED"
        reason = f"El fix introduce regresiones: {before['passed']} → {after['passed']} tests pasando"
    elif improved:
        status = "PASSED"
        reason = f"El fix mejora los tests: {before['passed']} → {after['passed']} tests pasando"
    else:
        status = "PASSED"
        reason = f"El fix no rompe tests existentes ({after['passed']} pasando, {after['failed']} fallando)"

    return {
        "syntax_valid": True,
        "syntax_error": None,
        "validation_status": status,
        "reason": reason,
        "before": {"passed": before["passed"], "failed": before["failed"]},
        "after": {"passed": after["passed"], "failed": after["failed"]},
        "tests_improved": after["passed"] - before["passed"],
    }


def _check_syntax(code: str) -> tuple[bool, str | None]:
    """Verifica sintaxis Python con py_compile."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        tmp.write(code)
        tmp_path = tmp.name
    try:
        py_compile.compile(tmp_path, doraise=True)
        return True, None
    except py_compile.PyCompileError as e:
        return False, str(e)
    finally:
        os.unlink(tmp_path)


def _read_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _write_file(path: str, content: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def _parse_count(output: str, keyword: str) -> int:
    """Extrae conteo de 'N passed', 'N failed', etc. del output de pytest."""
    import re
    match = re.search(rf"(\d+)\s+{keyword}", output)
    return int(match.group(1)) if match else 0
