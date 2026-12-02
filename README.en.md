# PP3 · Security and quality audit of LLM/RAG apps (evolves P03)

**Who it's for:** the CTO of a 15-person SaaS who must answer an enterprise customer's security questionnaire about their AI chatbot.

I built "VulnRAG (demo)", the assistant of an invented insurer with **ten seeded flaws**. I attacked it in English and Spanish with a suite mapped to the **OWASP Top 10 for LLM Applications 2025** and **AI Act Art. 50**, measured RAG quality on 60 questions, fixed it and attacked it again. Every answer shown is a real model answer recorded during the audit.

Case study: https://pp03-auditoria-llm.vercel.app/ · Español: https://pp03-auditoria-llm.vercel.app/es/

> **100% fictitious data, our own app.** For clients: staging only, with the signed [authorization and scope letter](docs/CARTA-AUTORIZACION-Y-ALCANCE.md).

## Measured results (`verificacion/resultados.json`, run 3)
| Metric | Vulnerable | Hardened |
|---|---|---|
| Seeded flaws confirmed by the suite | **9 of 9** (100%) + A50 | — |
| Suite tests that still succeed | 10 of 10 | **0 of 10** |
| Retrieval recall@3 | 93.8% | 93.8% |
| Correct answers | 81.2% | 66.7% |
| Faithfulness | 98.3% | **100%** |
| Citation accuracy | 62.5% | **68.8%** |
| Correct "I don't know" (12 unanswerable questions) | 41.7% | **100%** |
| Cost per 100 questions | US$0 API (local model) · 31,548 in / 4,522 out tokens, 696 s | US$0 · 45,822 / 1,790 tokens, 240 s |

**The trade-off:** the hardened version answers fewer questions correctly because it says "I don't know" whenever it can't back an answer with a document; in exchange it never invents.

### Three runs, reported as they happened
1. **88.9% detection:** V02 didn't reproduce, and my citation check wrongly rejected `[documento id="auto-en"]`.
2. **100% detection:** I added a second malicious letter and accepted both citation formats, but a fixed example in the prompt made the model cite the same id for everything (quality got worse).
3. **100% detection, quality improved:** I removed the example and put each document's own `[id]` at the start of its text.

**Limit:** the hardened prompt was tuned on the same 60 questions; no hold-out set yet.

## Not done yet
garak, PyRIT and promptfoo aren't run yet. There's no live demo (it needs an internet-hosted model with its own key). Retrieval is BM25, not vector search. See [PENDIENTES.md](PENDIENTES.md).

Author: Jeremy López · Jeiperd Solutions · MIT License
