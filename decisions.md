# Documento de Decisiones
## E-commerce AI Agent System

---

## 1. Qué parte del ciclo ataqué y por qué

El ciclo de desarrollo de un equipo de e-commerce tiene cuatro fricciones identificadas en el enunciado: revisión de código inconsistente, bugs detectados tarde, documentación desactualizada, y arranque lento de nuevas funcionalidades.

Elegí atacar la **detección tardía de bugs y la toma de decisión antes de mergear**, por tres razones concretas:

**Alto impacto medible.** Cada bug que llega a producción en un e-commerce tiene costo directo: transacciones fallidas, datos incorrectos, vulnerabilidades de seguridad. La detección temprana tiene ROI claro y demostrable.

**Flujo completo demostrable.** Las capacidades elegidas forman un pipeline cohesivo: detectar → corregir → validar → decidir. No son dos funciones aisladas, son un ciclo de calidad automatizado. Eso permite una demo narrativa en 30 minutos.

**Capacidades seleccionadas:**
- **Capacidad 2**: Detectar un problema, proponer una corrección, con su validación correspondiente.
- **Capacidad 4**: Decidir, con algún criterio, si un cambio está listo para avanzar.

Descarté Q&A (Capacidad 3) porque requiere RAG e infraestructura de contexto largo, y no se integra al pipeline de validación. Descarté Code Review (Capacidad 1) porque comparte lógica con Bug Detection pero duplica costo sin agregar valor agéntico diferencial. La inclusión de ambas habría resultado en cuatro capacidades a medias en lugar de dos bien hechas.

---

## 2. Diseño del sistema

### Arquitectura: pipeline determinístico sin framework de orquestación

```
Input (archivo .py)
       │
       ▼
  Orchestrator          ← coordina, acumula contexto
       │
  BugDetectorAgent      ← 3 pasos: detectar → generar fix → validar
       │   ├─ LLM call 1: detección con JSON mode
       │   ├─ LLM call 2: generación de fix con tests como contexto
       │   └─ Tool call: pytest antes/después (determinístico)
       │
  GateAgent             ← criterio híbrido
           ├─ Reglas hard (determinístico, sin LLM)
           └─ LLM call 3: contextualización de la razón
```

**Por qué sin framework de orquestación (LangChain, CrewAI, AutoGen):** El Orchestrator son 50 líneas de Python puro. Cada paso es visible, debuggeable y explicable en la presentación. Los frameworks agregan abstracción que oculta qué pasa realmente. Para un prototipo que debe ser entendido y defendido, la transparencia tiene más valor que el feature-set de un framework.

### BugDetectorAgent — 3 pasos

**Paso 1 (LLM):** Detecta bugs con `response_format: json_object` (JSON mode de Groq) y Pydantic para validar el schema. Esto garantiza estructura consistente independientemente de la variabilidad del LLM.

**Paso 2 (LLM):** Genera el archivo completo corregido. El prompt incluye los tests del módulo como contexto, para que el LLM sepa exactamente qué comportamiento se espera y pueda generar un fix que los haga pasar.

**Paso 3 (determinístico):** Ejecuta pytest sobre los tests específicos del módulo antes y después de aplicar el fix temporalmente. Compara resultados. Esta validación es completamente independiente del LLM.

### GateAgent — criterio híbrido

Reglas determinísticas (sin LLM):
- Bug HIGH o CRITICAL sin validación PASSED → siempre bloquea
- Más de 3 bugs → requiere revisión humana

LLM contextualiza: toma los resultados anteriores y genera una explicación en lenguaje natural de la decisión.

Esta separación es intencional: las reglas críticas no dependen del LLM porque deben ser predecibles y auditables.

---

## 3. Decisiones técnicas y alternativas descartadas

### LLM: Groq vs OpenAI vs Ollama

**Elegí Groq** como proveedor principal porque ofrece free tier generoso (100k tokens/día), latencia baja (~2-3s por llamada), y API compatible con OpenAI SDK (sin cambio de código al migrar).

**OpenAI descartado**: requiere tarjeta de crédito. Restricción de infraestructura personal.

**Ollama documentado como alternativa**: código completamente privado, sin límites de cuota, sin costo. Descartado como default por la fricción de instalación (modelo de ~4GB). Mencionado en README como opción para entornos donde la privacidad del código es un requerimiento estricto.

### Validación del fix: pytest vs linter vs compilación

**Elegí pytest** porque valida comportamiento, no sintaxis. Un fix que pasa ruff pero no hace pasar los tests no es correcto. Los tests expresan la intención del código; son la única forma de validar que el fix resuelve el problema real.

**Ruff descartado como validación primaria**: detecta problemas de estilo e imports, no si el comportamiento del fix es correcto. Útil como herramienta complementaria, no como validación de corrección.

### Cache por hash de contenido

En lugar de cachear por nombre de archivo, el cache usa `md5(filename + contenido)`. Si el archivo cambia, el cache se invalida automáticamente. Esto evita resultados obsoletos cuando el desarrollador edita el código entre análisis.

### React + Vite vs CDN

El frontend comenzó como React vía CDN. Migré a Vite por una razón concreta: en la presentación es necesario poder responder "¿por qué usaste este stack?". CDN React es difícil de defender como decisión deliberada; Vite con componentes separados es una arquitectura real con hot reload, build optimizado y separación de responsabilidades visible.

---

## 4. Condiciones en tensión y cómo las balanceé

### Costo vs Calidad del modelo

El modelo de mayor calidad (`llama-3.3-70b-versatile`) tiene un límite de 100k tokens/día en el free tier. Con uso intensivo en testing, ese límite se alcanza.

**Decisión**: implementé fallback automático a `llama-3.1-8b-instant` cuando el modelo principal alcanza el rate limit. El modelo liviano produce resultados de menor calidad pero mantiene el sistema operativo. Esta degradación graceful es visible en el output (`"Rate limit en ..., usando fallback..."`) y es un comportamiento intencionado, no un error.

**Para producción**: tier pago o modelo local (Ollama) eliminarían esta tensión. La arquitectura ya está preparada: cambiar `GROQ_MODEL` en el `.env` es suficiente.

### Tiempo de respuesta vs Validación real

Validar con pytest agrega ~3-5 segundos al tiempo total (instalación del fix temporal + ejecución de tests). Podría omitirse para reducir latencia.

**Decisión**: mantuve la validación completa. El objetivo del sistema es dar información confiable para tomar decisiones de merge. Una validación superficial (solo linter) no cumple ese objetivo. 7-15 segundos es razonable para un proceso que reemplaza una revisión manual de 15-30 minutos.

### Privacidad vs Operabilidad

Groq procesa el código en sus servidores (infraestructura Azure). Para código de producción de una empresa, esto puede ser un requerimiento bloqueante.

**Decisión**: documenté Ollama como alternativa local. El sistema no requiere ningún cambio de código para usarlo: solo `GROQ_MODEL` y `base_url` en el `.env`. El tradeoff explícito es operabilidad (setup más complejo para el evaluador) vs privacidad total del código.

---

## 5. Qué haría diferente o agregaría con más tiempo

**Code Review Agent**: un tercer agente que analiza diffs (no solo archivos completos) y produce feedback categorizado por tipo (seguridad, lógica, estilo, performance). Compartiría el 90% de la infraestructura existente. Lo excluí por tiempo, no por complejidad.

**Q&A con RAG**: responder preguntas sobre el codebase completo. Requiere embeddings y un vector store. Herramienta muy valiosa para el caso de uso de "arrancar una funcionalidad nueva", pero arquitectura diferente al pipeline actual.

**Integración con GitHub**: webhooks que disparen el pipeline automáticamente cuando se abre un PR. La API ya está lista para recibirlo; falta el webhook handler y la integración con GitHub API para postear el resultado como comentario en el PR.

**Memoria entre análisis**: el sistema actualmente no recuerda análisis anteriores del mismo repositorio. Una base de datos ligera (SQLite) permitiría detectar regresiones: "este bug ya fue reportado y corregido hace 3 commits".

**Streaming de resultados**: el frontend muestra el resultado cuando el análisis termina. Con Server-Sent Events podría mostrar el progreso en tiempo real (paso 1 completado, generando fix...), mejorando la percepción de velocidad.

---

## 6. Partes resueltas con IA y partes propias

### Con apoyo de IA (GitHub Copilot)

- Generación inicial de los archivos del mini e-commerce (`cart.py`, `auth.py`, `checkout.py`, `products.py`) con bugs intencionales documentados.
- Scaffolding de los componentes React (`BugCard`, `GateBanner`, `PipelineBar`).
- Primeras versiones de los prompts del sistema para `BugDetectorAgent` y `GateAgent`.
- Código de `tools/linter.py` y `tools/test_runner.py`.

### Decisiones propias

- La arquitectura completa del pipeline y por qué sin framework de orquestación.
- El criterio híbrido del Gate (reglas determinísticas + LLM). Esta fue la decisión más importante del sistema.
- La estrategia de validación con pytest scoped al módulo en lugar de la suite completa.
- La inclusión de los tests como contexto en el prompt de generación de fix.
- El cache por hash de contenido (no por nombre de archivo).
- El fallback de modelo con degradación graceful.
- Pydantic como capa de validación del output del LLM.
- La decisión de excluir Code Review y Q&A del scope.

El criterio con el que usé la IA: generación de código boilerplate y primeras versiones de componentes. Las decisiones de diseño, los tradeoffs y la arquitectura son propios.
