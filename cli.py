"""
CLI del sistema de agentes.

Uso:
    python cli.py analyze <archivo>

Ejemplos:
    python cli.py analyze mini_ecommerce/cart.py
    python cli.py analyze mini_ecommerce/auth.py
"""

import argparse
import sys
import json


def cmd_analyze(file_path: str, output_format: str = "text") -> None:
    """Corre el pipeline completo y muestra el resultado."""
    from agents.orchestrator import Orchestrator

    print(f"\nAnalizando: {file_path}")
    print("-" * 50)

    try:
        orchestrator = Orchestrator()
        result = orchestrator.run(file_path)
    except FileNotFoundError:
        print(f"ERROR: Archivo no encontrado: {file_path}")
        sys.exit(1)

    if output_format == "json":
        # Excluir fixed_code del JSON para no saturar la salida
        output = {k: v for k, v in result.items() if k != "fixed_code"}
        output["bug_detector"] = {
            k: v for k, v in result["bug_detector"].items() if k != "fixed_code"
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))
        return

    # Formato texto legible
    bd = result["bug_detector"]
    gate = result["gate"]

    print(f"\n{'BUG DETECTOR':=^50}")
    print(f"  Archivo:      {bd['file']}")
    print(f"  Bugs:         {bd['bug_count']} encontrados ({bd['critical_count']} críticos)")
    print(f"  Fix:          {'generado' if bd['fixed_code'] else 'no generado'}")
    print(f"  Validacion:   {bd['validation_status']}")

    if bd.get("validation_detail"):
        detail = bd["validation_detail"]
        before = detail.get("before", {})
        after = detail.get("after", {})
        if before and after:
            improved = detail.get("tests_improved", 0)
            arrow = f"+{improved} tests" if improved > 0 else "sin cambio"
            print(f"  Tests:        {before.get('passed')}✓/{before.get('failed')}✗ → {after.get('passed')}✓/{after.get('failed')}✗  ({arrow})")

    print(f"\n  {'Bugs encontrados':}")
    for bug in bd["bugs"]:
        severity_icon = {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡", "LOW": "🟢"}.get(bug["severity"], "⚪")
        print(f"    {severity_icon} [{bug['severity']}] {bug['id']} linea {bug['line']} - {bug['category']}")
        print(f"       {bug['description']}")

    print(f"\n{'GATE DECISION':=^50}")
    decision_icon = {"APPROVE": "✅", "WARN": "⚠️", "BLOCK": "🚫"}.get(gate["decision"], "❓")
    print(f"  {decision_icon}  {gate['decision']} — Listo para PR: {'SI' if result['ready_to_merge'] else 'NO'}")
    print(f"  Razon: {gate['reason']}")

    if gate["blockers"]:
        print(f"  Blockers: {', '.join(gate['blockers'])}")
    if gate.get("observations"):
        print(f"  Notas:    {', '.join(gate['observations'])}")

    print(f"\n  Tiempo total: {result['elapsed_seconds']}s")
    print("-" * 50)


def main():
    parser = argparse.ArgumentParser(
        description="Sistema de agentes para análisis de código e-commerce",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python cli.py analyze mini_ecommerce/cart.py
  python cli.py analyze mini_ecommerce/auth.py
  python cli.py analyze mini_ecommerce/cart.py --format json
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Comando a ejecutar")

    analyze_parser = subparsers.add_parser("analyze", help="Analiza un archivo Python")
    analyze_parser.add_argument("file", help="Ruta al archivo a analizar")
    analyze_parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Formato de salida (default: text)",
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    if args.command == "analyze":
        cmd_analyze(args.file, output_format=args.format)


if __name__ == "__main__":
    main()
