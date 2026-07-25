# E-commerce AI Agent System

Sistema de dos agentes de IA coordinados que analiza código de un equipo de e-commerce, detecta bugs con propuesta de fix validado, y decide si un cambio está listo para avanzar al siguiente paso del ciclo de desarrollo.

## Capacidades

| Capacidad | Agente | Descripción |
|---|---|---|
| **Bug Detection + Fix** | `BugDetectorAgent` | Detecta bugs, genera archivo corregido, valida con pytest |
| **Gate Decision** | `GateAgent` | Decide go / warn / no-go con criterio híbrido |

## Requisitos

- Python 3.11+
- Node.js 18+ (solo para desarrollo del frontend)
- Cuenta gratuita en [console.groq.com](https://console.groq.com) → API Key

## Instalación

```bash
# 1. Clonar el repositorio
git clone <repo-url>
cd Reto_Tecnico_CANDIDATO_v2-IA-

# 2. Instalar dependencias Python
pip install -r requirements.txt

# 3. Configurar API key
cp .env.example .env
# Editar .env y poner tu GROQ_API_KEY
```

## Uso

### CLI (recomendado para demo)

```bash
# Analizar un archivo
python cli.py analyze mini_ecommerce/cart.py
python cli.py analyze mini_ecommerce/auth.py
python cli.py analyze mini_ecommerce/utils.py

# Output en JSON
python cli.py analyze mini_ecommerce/cart.py --format json
```

### API REST + Frontend

```bash
# Iniciar servidor
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000

# Frontend en: http://127.0.0.1:8000
# Swagger UI en: http://127.0.0.1:8000/docs

# Ejemplo cURL
curl -X POST http://127.0.0.1:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"file_path": "mini_ecommerce/cart.py"}'
```

### Frontend en modo desarrollo (hot reload)

```bash
# Requiere el servidor FastAPI corriendo en :8000
cd frontend
node_modules/.bin/vite.cmd --config vite.config.js  # Windows
# o: npx vite (desde la carpeta frontend)
# Disponible en: http://localhost:5173
```

## Escenarios de demo

| Archivo | Bugs | Severidad | Gate | Qué muestra |
|---|---|---|---|---|
| `mini_ecommerce/auth.py` | 4 | CRITICAL/HIGH | 🚫 BLOCK | Bugs de seguridad críticos sin validar |
| `mini_ecommerce/cart.py` | 3-4 | HIGH/MEDIUM | ⚠️ WARN | Bugs con fix válido pero requiere revisión |
| `mini_ecommerce/utils.py` | 2 | LOW | ✅ APPROVE | Bugs menores con fix validado — puede avanzar |

## Estructura del proyecto

```
├── agents/
│   ├── orchestrator.py      # Coordina BugDetector → Gate
│   ├── bug_detector.py      # Detecta bugs, genera fix, valida con pytest
│   ├── gate_agent.py        # Criterio go/warn/no-go
│   └── base_agent.py        # Interfaz común
├── tools/
│   ├── file_reader.py       # Lectura de archivos
│   ├── linter.py            # ruff check
│   └── test_runner.py       # pytest + validate_fix_with_tests
├── mini_ecommerce/          # Codebase de ejemplo con bugs intencionales
│   ├── cart.py
│   ├── auth.py
│   ├── checkout.py
│   ├── products.py
│   └── utils.py
├── tests/                   # Tests que fallan por diseño (bugs expuestos)
├── api/
│   ├── main.py              # FastAPI
│   └── static/              # Frontend React compilado
├── frontend/                # React 18 + Vite 5
├── cli.py                   # Interfaz de línea de comandos
├── config.py                # Cliente Groq (LLM)
└── requirements.txt
```

## Variables de entorno

| Variable | Requerida | Descripción |
|---|---|---|
| `GROQ_API_KEY` | ✅ | API key de Groq (free tier suficiente) |
| `GROQ_MODEL` | ❌ | Modelo a usar (default: `llama-3.3-70b-versatile`) |

## Notas operativas

- **Rate limit**: el free tier de Groq tiene 100k tokens/día. El sistema hace fallback automático a `llama-3.1-8b-instant` si se agota.
- **Cache**: el servidor FastAPI cachea resultados por hash del archivo. Segundo análisis del mismo archivo = instantáneo.
- **Tiempo de respuesta**: 7-15s por análisis en primer run, <0.1s con cache.

