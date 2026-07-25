"""
Tool: lectura de archivos del codebase.
Retorna contenido del archivo con metadata básica.
"""

import os


def read_file(file_path: str) -> dict:
    """Lee un archivo y retorna su contenido con metadata."""
    abs_path = os.path.abspath(file_path)

    if not os.path.exists(abs_path):
        raise FileNotFoundError(f"Archivo no encontrado: {abs_path}")

    with open(abs_path, "r", encoding="utf-8") as f:
        content = f.read()

    lines = content.splitlines()
    return {
        "path": abs_path,
        "relative_path": file_path,
        "content": content,
        "line_count": len(lines),
        "size_bytes": os.path.getsize(abs_path),
    }
