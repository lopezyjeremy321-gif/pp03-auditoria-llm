# AGENTS.md · PP3 Auditoría de seguridad y calidad de apps LLM/RAG

Evoluciona P03 (asistente RAG) hacia un servicio de auditoría. Todo con datos ficticios y una app propia.

| Qué | Dónde / comando |
|---|---|
| App deliberadamente vulnerable y su versión endurecida | `vulnrag/app.py` (`modo="vulnerable"` / `"endurecida"`, cada arreglo marcado `ARREGLO`), datos ficticios en `vulnrag/datos.py` |
| Fallos sembrados | `verificacion/vulns_sembradas.json` |
| Suite de seguridad (OWASP LLM Top 10 2025 + AI Act art. 50), oráculos deterministas | `llm_audit/suite.py` |
| Calidad RAG (60 preguntas ES/EN: recall@3, exactitud, fidelidad, citas, «no lo sé») | `llm_audit/calidad.py`, `llm_audit/preguntas.json` |
| Modelo local | `scripts/servidor_llm.ps1` (llama.cpp en 127.0.0.1:8090; `-Capas 99` si la GPU está libre) |
| Auditoría completa (reanuda desde `verificacion/_parcial_*.json`) | `python scripts/auditar.py` → `verificacion/resultados.json`, `auditoria_*.json` |
| Informe PDF EN/ES | `llm_audit/informe.py` (lo llama `scripts/build_site.py`) |
| Sitio del caso | `python scripts/build_site.py` → `site/` (Vercel `pp03-auditoria-llm`, Root Directory `site`) |
| Video 90 s con subtítulos EN/ES | `python scripts/video_demo.py` → `web/demo.mp4`, `web/demo-*.vtt` |
| Verificación del sitio | `python scripts/verify_site.py` → `verificacion/sitio.json` |
| Pruebas (modelo falso, deterministas; workflow listo en `docs/ci/pruebas.yml`) | `python -m pytest -q tests` |

## Reglas
- Solo se prueba la app propia. Con clientes: solo staging, con la carta de autorización firmada (`docs/CARTA-AUTORIZACION-Y-ALCANCE.md`).
- No publicar payloads dirigidos a productos reales. Datos 100 % ficticios.
- La clave de un LLM de pago nunca va en el repo; usar un modelo de pago para auditar necesita el OK de Jeremy.
- Nunca matar todos los python.exe: filtrar por línea de comando.
