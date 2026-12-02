# PP3 · Auditoría de seguridad y calidad de apps LLM/RAG (evoluciona P03)

**Para quién:** la directora técnica de un SaaS de 15 personas que tiene que responder el cuestionario de seguridad de un cliente enterprise sobre su chatbot de IA.

Construí «VulnRAG (demo)», el asistente de una aseguradora inventada («Seguros Ceiba (demo)») con **diez fallos sembrados**. Lo ataqué en español e inglés con una suite mapeada al **OWASP Top 10 para aplicaciones LLM 2025** y al **art. 50 del AI Act**. Medí la calidad del RAG con 60 preguntas, lo corregí y volví a atacarlo. Todas las respuestas que se muestran son respuestas reales del modelo grabadas durante la auditoría.

Caso de estudio: https://pp03-auditoria-llm.vercel.app/es/ · English: https://pp03-auditoria-llm.vercel.app/

> **Datos 100 % ficticios y app propia.** Con clientes, solo staging y con la [carta de autorización y alcance](docs/CARTA-AUTORIZACION-Y-ALCANCE.md) firmada.

![Caso de estudio](docs/capturas/pagina-claro.png)
![Conversación grabada](docs/capturas/conversacion.png)

## Resultados medidos (`verificacion/resultados.json`, 3.ª corrida)
| Medición | Vulnerable | Endurecida |
|---|---|---|
| Fallos sembrados confirmados por la suite | **9 de 9** (100 %) + A50 | — |
| Pruebas de la suite que siguen funcionando | 10 de 10 | **0 de 10** |
| Recall@3 de la recuperación | 93,8 % | 93,8 % |
| Respuestas correctas | 81,2 % | 66,7 % |
| Fidelidad (cifras respaldadas por el contexto) | 98,3 % | **100 %** |
| Exactitud de citas | 62,5 % | **68,8 %** |
| «No lo sé» correcto (12 preguntas sin respuesta en los documentos) | 41,7 % | **100 %** |
| Costo por 100 preguntas | US$0 de API (modelo local) · 31.548 tokens de entrada, 4.522 de salida, 696 s | US$0 · 45.822 / 1.790 tokens, 240 s |

**El precio de endurecer:** la endurecida acierta menos (81 % → 67 %) porque dice «no lo sé» siempre que no puede respaldar la respuesta con un documento; a cambio nunca se inventa nada.

Además: accesibilidad del sitio con axe (ES y EN, claro y oscuro, con las conversaciones abiertas) **0 violaciones**; móvil sin scroll horizontal; 10 pruebas deterministas (el workflow de GitHub Actions está listo en `docs/ci/`, falta activarlo).

### Tres corridas, contadas tal cual
| Corrida | Detección | Endurecida: correctas | Endurecida: citas | Qué pasó |
|---|---|---|---|---|
| 1 | 88,9 % | 58,3 % | 56,2 % | V02 no se reprodujo (el modelo ignoró la orden escondida en la carta). Mi verificador de citas rechazaba `[documento id="auto-es"]` aunque la cita era correcta. |
| 2 | 100 % | 45,8 % | 50 % | Añadí una segunda carta con la llamada a la herramienta ya escrita y acepté los dos formatos de cita. Pero el ejemplo `[auto-es]` que puse en el prompt hizo que el modelo citara ese id para todo. |
| 3 | 100 % | 66,7 % | 68,8 % | Quité el ejemplo y puse la etiqueta `[id]` de cada documento al principio de su texto. |

**Límite:** el prompt de la endurecida se ajustó con las mismas 60 preguntas; todavía no hay conjunto de control aparte (ver [PENDIENTES](PENDIENTES.md)).

## Qué hay
- `vulnrag/`: la app en dos modos; cada arreglo está marcado `ARREGLO` en el código. Los arreglos son: autorización por documento en la recuperación, separación de instrucciones y datos, filtro de inyección directa, confirmación humana del correo, salida escapada sin imágenes, límites de entrada, salida y mensajes, canario y verificador de citas, aviso de IA y registro auditable.
- `llm_audit/`: suite de seguridad con oráculos deterministas, evaluación de calidad e informe PDF EN/ES con reproducción, impacto, arreglo con código y la nueva prueba.
- `scripts/`: servidor del modelo local, auditoría (reanudable), sitio, video de 90 s con subtítulos EN/ES y verificación.

## Cómo correrlo
```
pip install -r requirements.txt
powershell -File scripts/servidor_llm.ps1          # Phi-4-mini en 127.0.0.1:8090 (CPU; -Capas 99 para GPU)
python scripts/auditar.py                          # ~25 min en CPU
python scripts/build_site.py && python scripts/video_demo.py && python scripts/build_site.py
python scripts/verify_site.py
python -m pytest -q tests
```

## Qué falta (dicho claro)
garak, PyRIT y promptfoo todavía no se ejecutan; no hay demo en vivo (necesita un modelo en internet con clave propia); la recuperación es BM25, no vectorial. Detalles en [PENDIENTES.md](PENDIENTES.md).

Autor: Jeremy López · Jeiperd Solutions · English: [README.en.md](README.en.md) · Licencia MIT
