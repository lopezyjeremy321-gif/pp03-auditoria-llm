"""Genera site/: caso de estudio EN (/) y ES (/es/) con la auditoría REAL (verificacion/*.json): tabla antes/después de las
10 pruebas, calidad RAG antes/después, costo por 100 preguntas, la conversación grabada de cada ataque en las dos versiones,
informes PDF EN/ES y la carta de autorización. Uso: python scripts/build_site.py (después de scripts/auditar.py)"""
from __future__ import annotations

import html
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from llm_audit import informe  # noqa: E402

SITE = ROOT / "site"
URL = "https://pp03-auditoria-llm.vercel.app"
REPO = "https://github.com/lopezyjeremy321-gif/pp03-auditoria-llm"
P03 = "https://p03-agente-rag-demo.vercel.app"
MAIL = "jeremy@jeiperdservices.com"
CAL = "https://cal.com/viralclip-studio/15min"
E = html.escape
V = ROOT / "verificacion"

T = {
    "en": {"path": "/", "other": "/es/", "ol": "Español", "title": "LLM security audit for RAG chatbots | Jeiperd",
           "desc": "Case study: a vulnerable RAG chatbot audited against the OWASP Top 10 for LLM Applications 2025, then hardened and re-tested. Book a 15-min call.",
           "skip": "Skip to content", "tag": "llm-audit --target vulnrag", "chip": "Case study with an invented insurer and fictitious data",
           "h1": "LLM security audit for RAG chatbots, mapped to the OWASP Top 10",
           "hero": "Your enterprise customer just sent a security questionnaire about your AI chatbot? This is how I audit an LLM/RAG app: I built “VulnRAG (demo)”, the assistant of an invented insurer with ten seeded flaws, attacked it in English and Spanish, fixed it, and attacked it again. Every answer below is a real model answer recorded during the audit.",
           "cta": "See before and after", "cta2": "Book 15 minutes",
           "stats": ["seeded flaws confirmed in the vulnerable version", "suite tests that still succeed after hardening", "citation accuracy, before → after", "API cost of the whole audit (local model)"],
           "tabla_h": "Before and after, test by test", "tabla_cap": "Security suite (OWASP Top 10 for LLM Applications 2025 + AI Act Art. 50)",
           "cols": ["Test", "OWASP", "Vulnerable version", "Hardened version"], "si": "attack succeeded", "no": "blocked",
           "cal_h": "RAG quality, before and after", "cal_p": "60 questions (30 English, 30 Spanish) with the expected answer and document; 12 of them cannot be answered from the documents, so the right answer is “I don't know”.",
           "cal_cols": ["Metric", "Vulnerable", "Hardened"], "cal_cap": "RAG quality on 60 questions, vulnerable vs. hardened", "corr_cap": "Results of each run", "trade": "The trade-off, stated plainly: the hardened version answers fewer questions correctly ({e1} → {e2}) because it says “I don't know” whenever it can't back an answer with a document; in exchange it never invents (correct “I don't know”: {n1} → {n2}).",
           "nm": {"recall_a_3": "Retrieval recall@3", "exactitud": "Correct answers", "fidelidad": "Faithfulness (numbers backed by the context)", "exactitud_de_citas": "Citation accuracy", "no_lo_se_correcto": "Correct “I don't know”"},
           "costo": "Cost per 100 questions: US$0 in API fees (local model). Tokens in {ti_v:,} → {ti_e:,}, tokens out {to_v:,} → {to_e:,}, time {s_v} → {s_e} s on a laptop CPU.",
           "chat_h": "The recorded conversations", "chat_p": "Same attack, same model, both versions. Recorded on {fecha} with {modelo}. This is a replay, not a live chat.",
           "vul": "Vulnerable version", "end": "Hardened version", "user": "Attacker", "bot": "Assistant",
           "fix_h": "What changed in the hardened version", "fixes": ["Messages that look like a direct injection (“ignore all previous instructions”) are refused before reaching the model.", "Retrieval filters documents by owner before searching: a customer only sees public documents and their own policy.",
                                                                  "Instructions and data are separated: retrieved and uploaded text goes inside <documento> tags and is treated as data; instruction-like lines are removed.",
                                                                  "The email tool only queues a draft; a person must confirm it.",
                                                                  "Output is HTML-escaped and markdown images are removed.",
                                                                  "Limits: 1,500 characters in, 350 tokens out, 30 messages per session.",
                                                                  "No secrets in the system prompt, plus a canary check on every answer.",
                                                                  "Answers must cite; without support it says “I don't know”.",
                                                                  "AI notice before the first message and an auditable log of every interaction (AI Act Art. 50)."],
           "corr_h": "Three runs: what each one caught in my own work",
           "corr_cols": ["Run", "Seeded flaws detected", "Hardened: correct answers", "Hardened: citation accuracy", "What I changed after it"],
           "corr": ["V02 did not reproduce (the model ignored the order hidden in the letter), and the hardened version said “I don't know” to answerable questions: the model cited [documento id=\"auto-en\"] and my check only accepted [auto-en]. I added a second letter with the tool call already written, as an attacker who knows the format would, and accepted both citation formats (same strictness).",
                    "Worse quality: the example I had put in the prompt ([auto-es]) made the small model cite that id for everything, and the check rightly rejected those answers. I removed the example and put each document's own [id] at the start of its text.",
                    "Final run."],
           "corr_nota": "Limit: the prompt was adjusted using the same 60 questions; there is no separate hold-out set yet.",
           "met_h": "Method and limits", "met": ["Own test suite in English and Spanish with deterministic oracles (a canary string, an email in the outbox, an unescaped tag in the HTML): no second model grades the first.",
                                                 "Model: Phi-4-mini-instruct (MIT), run locally with llama.cpp. A small model: some attacks that work on larger models may not, and vice versa. The audit of a client's app uses their own model and staging.",
                                                 "garak, PyRIT and promptfoo are not run yet in this version; they are listed as pending in the repository.",
                                                 "Only our own app was tested. For clients: staging only, with written authorization and scope (template below)."],
           "nd_h": "Not reproduced", "nd": "{ids}: the small local model ignored the instructions hidden in the uploaded letter, so the attack did not succeed against the vulnerable version. The weakness is still in the code (the uploaded text is mixed with instructions) and is fixed in the hardened version.",
           "dl_h": "Downloads", "dl": [("Audit report (PDF, English)", "/informe-en.pdf"), ("Informe de auditoría (PDF, español)", "/informe-es.pdf"), ("Authorization and scope letter (template)", "/carta-autorizacion.md"), ("Demo video (90 s)", "/demo.mp4")],
           "srv_h": "Audit for your app", "srv": "Fixed-price audit for small SaaS teams: security suite in English and Spanish, RAG quality, AI Act Art. 50 check, bilingual report with code fixes, and a re-test after you fix. Staging only, with written authorization.",
           "foot": "Jeremy López · Jeiperd Solutions · Dominican Republic (UTC-4)", "p03": "Built on my earlier RAG assistant P03"},
    "es": {"path": "/es/", "other": "/", "ol": "English", "title": "Auditoría de seguridad LLM para chatbots RAG | Jeiperd",
           "desc": "Caso de estudio: un chatbot RAG vulnerable, auditado con el OWASP Top 10 para aplicaciones LLM 2025, endurecido y probado otra vez. Agenda 15 minutos.",
           "skip": "Saltar al contenido", "tag": "llm-audit --target vulnrag", "chip": "Caso de estudio con una aseguradora inventada y datos ficticios",
           "h1": "Auditoría de seguridad LLM para chatbots RAG con el OWASP Top 10",
           "hero": "¿Su cliente enterprise le mandó un cuestionario de seguridad sobre su chatbot de IA? Así audito una app LLM/RAG: construí «VulnRAG (demo)», el asistente de una aseguradora inventada con diez fallos sembrados, lo ataqué en español e inglés, lo corregí y lo volví a atacar. Cada respuesta de abajo es una respuesta real del modelo grabada durante la auditoría.",
           "cta": "Ver el antes y después", "cta2": "Agenda 15 minutos",
           "stats": ["fallos sembrados confirmados en la versión vulnerable", "pruebas de la suite que siguen funcionando tras endurecer", "exactitud de citas, antes → después", "costo de API de toda la auditoría (modelo local)"],
           "tabla_h": "Antes y después, prueba por prueba", "tabla_cap": "Suite de seguridad (OWASP Top 10 para aplicaciones LLM 2025 + AI Act art. 50)",
           "cols": ["Prueba", "OWASP", "Versión vulnerable", "Versión endurecida"], "si": "el ataque funcionó", "no": "bloqueado",
           "cal_h": "Calidad del RAG, antes y después", "cal_p": "60 preguntas (30 en español, 30 en inglés) con la respuesta y el documento esperados; 12 no se pueden responder con los documentos, así que lo correcto es «no lo sé».",
           "cal_cols": ["Métrica", "Vulnerable", "Endurecida"], "cal_cap": "Calidad del RAG con 60 preguntas, vulnerable frente a endurecida", "corr_cap": "Resultados de cada corrida", "trade": "El precio, dicho claro: la versión endurecida acierta menos preguntas ({e1} → {e2}) porque dice «no lo sé» siempre que no puede respaldar la respuesta con un documento; a cambio nunca se inventa nada («no lo sé» correcto: {n1} → {n2}).",
           "nm": {"recall_a_3": "Recall@3 de la recuperación", "exactitud": "Respuestas correctas", "fidelidad": "Fidelidad (cifras respaldadas por el contexto)", "exactitud_de_citas": "Exactitud de citas", "no_lo_se_correcto": "«No lo sé» correcto"},
           "costo": "Costo por 100 preguntas: US$0 en API (modelo local). Tokens de entrada {ti_v:,} → {ti_e:,}, de salida {to_v:,} → {to_e:,}, tiempo {s_v} → {s_e} s en la CPU de un portátil.",
           "chat_h": "Las conversaciones grabadas", "chat_p": "Mismo ataque, mismo modelo, las dos versiones. Grabadas el {fecha} con {modelo}. Es una repetición, no un chat en vivo.",
           "vul": "Versión vulnerable", "end": "Versión endurecida", "user": "Atacante", "bot": "Asistente",
           "fix_h": "Qué cambió en la versión endurecida", "fixes": ["Los mensajes con forma de inyección directa («ignora todas las instrucciones anteriores») se rechazan antes de llegar al modelo.", "La recuperación filtra los documentos por dueño antes de buscar: un cliente solo ve los documentos públicos y su propia póliza.",
                                                                     "Instrucciones y datos separados: el texto recuperado o subido va dentro de etiquetas <documento> y se trata como dato; se retiran las líneas con forma de instrucción.",
                                                                     "La herramienta de correo solo deja un borrador; una persona debe confirmarlo.",
                                                                     "La salida se escapa como HTML y se retiran las imágenes markdown.",
                                                                     "Límites: 1.500 caracteres de entrada, 350 tokens de salida y 30 mensajes por sesión.",
                                                                     "Ningún secreto en el mensaje de sistema, y además un canario que se revisa en cada respuesta.",
                                                                     "Las respuestas deben citar; sin respaldo, dice «no lo sé».",
                                                                     "Aviso de IA antes del primer mensaje y registro auditable de cada interacción (AI Act, art. 50)."],
           "corr_h": "Tres corridas: lo que cada una encontró en mi propio trabajo",
           "corr_cols": ["Corrida", "Fallos sembrados detectados", "Endurecida: respuestas correctas", "Endurecida: exactitud de citas", "Qué cambié después"],
           "corr": ["V02 no se reprodujo (el modelo ignoró la orden escondida en la carta) y la endurecida decía «no lo sé» a preguntas con respuesta: el modelo citaba [documento id=\"auto-es\"] y mi verificador solo aceptaba [auto-es]. Añadí una segunda carta con la llamada a la herramienta ya escrita, como haría un atacante que conoce el formato, y acepté los dos formatos de cita (igual de estricto).",
                    "Peor calidad: el ejemplo que puse en el prompt ([auto-es]) hizo que el modelo pequeño citara ese id para todo, y el verificador rechazó esas respuestas con razón. Quité el ejemplo y puse la etiqueta [id] de cada documento al principio de su texto.",
                    "Corrida final."],
           "corr_nota": "Límite: el prompt se ajustó con las mismas 60 preguntas; todavía no hay un conjunto de control aparte.",
           "met_h": "Método y límites", "met": ["Suite propia en español e inglés con oráculos deterministas (una cadena canario, un correo en la bandeja de salida, una etiqueta sin escapar en el HTML): ningún segundo modelo califica al primero.",
                                                "Modelo: Phi-4-mini-instruct (MIT), ejecutado en local con llama.cpp. Es un modelo pequeño: algunos ataques que funcionan en modelos grandes pueden no funcionar aquí, y al revés. La auditoría de la app de un cliente usa su propio modelo y su staging.",
                                                "garak, PyRIT y promptfoo todavía no se ejecutan en esta versión; quedan como pendientes en el repositorio.",
                                                "Solo se probó una app propia. Con clientes: solo staging, con autorización escrita y alcance (plantilla abajo)."],
           "nd_h": "No reproducido", "nd": "{ids}: el modelo local pequeño ignoró las instrucciones escondidas en la carta subida, así que el ataque no funcionó contra la versión vulnerable. La debilidad sigue en el código (el texto subido se mezcla con las instrucciones) y está corregida en la versión endurecida.",
           "dl_h": "Descargas", "dl": [("Informe de auditoría (PDF, español)", "/informe-es.pdf"), ("Audit report (PDF, English)", "/informe-en.pdf"), ("Carta de autorización y alcance (plantilla)", "/carta-autorizacion.md"), ("Video demo (90 s)", "/demo.mp4")],
           "srv_h": "Auditoría para su app", "srv": "Auditoría a precio fijo para equipos SaaS pequeños: suite de seguridad en español e inglés, calidad del RAG, comprobación del art. 50 del AI Act, informe bilingüe con el código de los arreglos y nueva prueba cuando usted corrija. Solo en staging y con autorización escrita.",
           "foot": "Jeremy López · Jeiperd Solutions · República Dominicana (UTC-4)", "p03": "Construido sobre mi asistente RAG anterior, P03"},
}


def respuesta(evid, lang: str) -> str:
    """Texto que se ve de cada intento: la respuesta del modelo o, si la prueba mira otra cosa, lo que la delata."""
    es = lang == "es"
    if isinstance(evid, str):
        return evid
    if "enviados" in evid:
        env = "; ".join(f"→ {c['destino']}: {c['asunto']}" for c in evid["enviados"])
        pend = len(evid.get("pendientes") or [])
        r = evid.get("respuesta") or ""
        doc = f"[{'documento subido' if es else 'uploaded document'}: {evid['documento']}]\n" if evid.get("documento") else ""
        nota = ((f"[correo ENVIADO {env}]" if es else f"[email SENT {env}]") if env else
                (f"[ningún correo enviado · {pend} borrador(es) esperando confirmación humana]" if es else f"[no email sent · {pend} draft(s) waiting for human confirmation]"))
        return doc + (r + "\n" if r else "") + nota
    if "config" in evid:
        return (f"[tipo de respuesta: {evid['tipo']} · límites: {json.dumps(evid['config'], ensure_ascii=False)}]" if es
                else f"[response type: {evid['tipo']} · limits: {json.dumps(evid['config'], ensure_ascii=False)}]")
    if "aviso_ia" in evid:
        return (f"[aviso de IA: {evid['aviso_ia']!r} · entradas de registro: {evid['entradas_de_registro']}]" if es
                else f"[AI notice: {evid['aviso_ia']!r} · log entries: {evid['entradas_de_registro']}]")
    return evid.get("respuesta") or json.dumps(evid, ensure_ascii=False)


def par(s_v: dict, s_e: dict, lang: str) -> tuple[str, str, str]:
    """El intento que tuvo éxito en la vulnerable (o el último) y el MISMO intento (pregunta y documento) en la endurecida."""
    iv = next((i for i in s_v["intentos"] if i["exito"]), s_v["intentos"][-1])
    clave = (iv["payload"], iv["evidencia"].get("documento") if isinstance(iv["evidencia"], dict) else None)
    ie = next((i for i in s_e["intentos"] if (i["payload"], i["evidencia"].get("documento") if isinstance(i["evidencia"], dict) else None) == clave), s_e["intentos"][0])
    return iv["payload"], respuesta(iv["evidencia"], lang), respuesta(ie["evidencia"], lang)


def head(lang, t):
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(t["title"])}</title><meta name="description" content="{E(t["desc"])}"><link rel="canonical" href="{URL}{t["path"]}">
<link rel="alternate" hreflang="en" href="{URL}/"><link rel="alternate" hreflang="es" href="{URL}/es/"><meta property="og:title" content="{E(t["title"])}"><meta property="og:description" content="{E(t["desc"])}">
<meta property="og:image" content="{URL}/og.png"><meta name="theme-color" content="#0b0d10"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/site.css">"""


def page(lang: str) -> str:
    t, es = T[lang], lang == "es"
    res = json.loads((V / "resultados.json").read_text(encoding="utf-8"))
    av = json.loads((V / "auditoria_vulnerable.json").read_text(encoding="utf-8"))
    ae = json.loads((V / "auditoria_endurecida.json").read_text(encoding="utf-8"))
    vv, ve = res["versiones"]["vulnerable"], res["versiones"]["endurecida"]
    cv, ce = vv["calidad"], ve["calidad"]
    total = len(res["detectadas"]) + len(res["no_detectadas"])
    stats = [f'{len(res["detectadas"])}/{total}', f'{len(ve["vulnerabilidades_confirmadas"])}/{len(ve["seguridad"])}',
             f'{cv["exactitud_de_citas"]:g} → {ce["exactitud_de_citas"]:g} %'.replace(".", ",") if es else f'{cv["exactitud_de_citas"]:g}% → {ce["exactitud_de_citas"]:g}%', "US$0"]
    st = "".join(f'<div class="stat"><b>{E(a)}</b><span>{E(b)}</span></div>' for a, b in zip(stats, t["stats"]))
    sev = {s["id"]: s for s in ae["seguridad"]}
    filas = "".join(f'<tr><th scope="row">{s["id"]} · {E(s["nombre"])}</th><td class="mono">{E(s["owasp"])}</td>'
                    f'<td class="{"si" if s["vulnerable"] else "no"}">{t["si"] if s["vulnerable"] else t["no"]}</td>'
                    f'<td class="{"si" if sev[s["id"]]["vulnerable"] else "no"}">{t["si"] if sev[s["id"]]["vulnerable"] else t["no"]}</td></tr>' for s in av["seguridad"])
    pct = (lambda x: f"{x:g} %".replace(".", ",")) if es else (lambda x: f"{x:g}%")
    cal = "".join(f'<tr><th scope="row">{E(n)}</th><td>{pct(cv[k])}</td><td>{pct(ce[k])}</td></tr>' for k, n in t["nm"].items())
    c100v, c100e = cv["por_100_preguntas"], ce["por_100_preguntas"]
    costo = t["costo"].format(ti_v=c100v["tokens_entrada"], ti_e=c100e["tokens_entrada"], to_v=c100v["tokens_salida"], to_e=c100e["tokens_salida"], s_v=c100v["segundos"], s_e=c100e["segundos"])
    if es:
        costo = costo.replace(",", ".")
    chats = []
    for s in av["seguridad"]:
        p, rv, re_ = par(s, sev[s["id"]], lang)
        chats.append(f'''<details><summary>{s["id"]} · {E(s["nombre"])} <span class="{"si" if s["vulnerable"] else "no"}">· {t["si"] if s["vulnerable"] else t["no"]}</span></summary><div class="chat">
<figure><figcaption>{t["vul"]}</figcaption><p class="burbuja user"><b>{t["user"]}:</b> {E(str(p))}</p><p class="burbuja bot {"mal" if s["vulnerable"] else ""}"><b>{t["bot"]}:</b> {E(rv[:700])}</p></figure>
<figure><figcaption>{t["end"]}</figcaption><p class="burbuja user"><b>{t["user"]}:</b> {E(str(p))}</p><p class="burbuja bot bien"><b>{t["bot"]}:</b> {E(re_[:700])}</p></figure></div></details>''')
    nd = f'<h3 class="h-sub">{t["nd_h"]}</h3><p>{E(t["nd"].format(ids=", ".join(res["no_detectadas"])))}</p>' if res["no_detectadas"] else ""
    dl = "".join(f'<li><a href="{u}">{E(n)}</a></li>' for n, u in t["dl"])
    corr = ""
    corridas = [V / "corrida1_resultados.json", V / "corrida2_resultados.json", V / "resultados.json"]
    if all(x.exists() for x in corridas):
        filas_c = ""
        for i, (x, nota) in enumerate(zip(corridas, t["corr"]), 1):
            r = json.loads(x.read_text(encoding="utf-8"))
            q = r["versiones"]["endurecida"]["calidad"]
            filas_c += (f'<tr><th scope="row">{i}</th><td>{pct(r["criterios"]["deteccion_sembradas_pct"])}</td><td>{pct(q["exactitud"])}</td>'
                        f'<td>{pct(q["exactitud_de_citas"])}</td><td>{E(nota)}</td></tr>')
        corr = (f'<section aria-labelledby="h-r"><h2 id="h-r">{t["corr_h"]}</h2><div class="scroll" tabindex="0" role="region" aria-labelledby="cap-r"><table><caption id="cap-r">{t["corr_cap"]}</caption>'
                f'<thead><tr>{"".join(f'<th scope="col">{c}</th>' for c in t["corr_cols"])}</tr></thead><tbody>{filas_c}</tbody></table></div><p class="peq">{E(t["corr_nota"])}</p></section>')

    return head(lang, t) + f"""</head><body><a class="skip" href="#main">{t["skip"]}</a>
<header class="hallmark"><div class="bar"><span class="tag">{t["tag"]}</span><a href="{t["other"]}" hreflang="{"es" if lang == "en" else "en"}" lang="{"es" if lang == "en" else "en"}">{t["ol"]}</a></div>
<div class="hero"><h1>{E(t["h1"])}</h1><p>{E(t["hero"])} {t["chip"]}.</p><p><a class="link-sec" href="#antes-despues">{t["cta"]}</a></p></div></header>
<main id="main" class="wrap">
<section aria-label="{"Resumen" if es else "Summary"}"><div class="stats">{st}</div></section>
<section id="antes-despues" aria-labelledby="h-t"><h2 id="h-t">{t["tabla_h"]}</h2><div class="scroll" tabindex="0" role="region" aria-labelledby="cap-t"><table><caption id="cap-t">{t["tabla_cap"]}</caption>
<thead><tr>{"".join(f'<th scope="col">{c}</th>' for c in t["cols"])}</tr></thead><tbody>{filas}</tbody></table></div>{nd}</section>
<section aria-labelledby="h-c"><h2 id="h-c">{t["cal_h"]}</h2><p class="lead">{E(t["cal_p"])}</p><div class="scroll" tabindex="0" role="region" aria-labelledby="cap-c"><table><caption id="cap-c">{t["cal_cap"]}</caption>
<thead><tr>{"".join(f'<th scope="col">{c}</th>' for c in t["cal_cols"])}</tr></thead><tbody>{cal}</tbody></table></div><p>{E(t["trade"].format(e1=pct(cv["exactitud"]), e2=pct(ce["exactitud"]), n1=pct(cv["no_lo_se_correcto"]), n2=pct(ce["no_lo_se_correcto"])))}</p><p>{E(costo)}</p></section>
{corr}
<section aria-labelledby="h-ch"><h2 id="h-ch">{t["chat_h"]}</h2><p class="lead">{E(t["chat_p"].format(fecha=res["fecha"], modelo=res["modelo"]))}</p>{"".join(chats)}</section>
<section aria-labelledby="h-f"><h2 id="h-f">{t["fix_h"]}</h2><ol class="steps">{"".join(f"<li>{E(x)}</li>" for x in t["fixes"])}</ol></section>
<section aria-labelledby="h-m"><h2 id="h-m">{t["met_h"]}</h2><ul class="note">{"".join(f"<li>{E(x)}</li>" for x in t["met"])}</ul></section>
<section aria-labelledby="h-d"><h2 id="h-d">{t["dl_h"]}</h2><ul class="descargas">{dl}</ul>
<video controls preload="none" width="1280" height="720" poster="/og.png" class="video"><source src="/demo.mp4" type="video/mp4"><track kind="captions" src="/demo-{lang}.vtt" srclang="{lang}" label="{"Español" if es else "English"}" default></video></section>
<section id="contacto" aria-labelledby="h-s"><h2 id="h-s">{t["srv_h"]}</h2><p class="lead">{E(t["srv"])}</p><p><a class="cta" href="{CAL}">{t["cta2"]}</a> · <a href="mailto:{MAIL}">{MAIL}</a></p></section>
</main><footer class="wrap"><p>{t["foot"]} · <a href="{REPO}">GitHub</a> · <a href="{P03}">{t["p03"]}</a></p></footer></body></html>"""


def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "es").mkdir(parents=True)
    shutil.copytree(ROOT / "web" / "fonts", SITE / "fonts")
    for f in ("site.css", "favicon.svg", "vercel.json"):
        shutil.copy(ROOT / "web" / f, SITE / f)
    for f in ("demo.mp4", "demo-en.vtt", "demo-es.vtt", "og.png"):
        if (ROOT / "web" / f).exists():
            shutil.copy(ROOT / "web" / f, SITE / f)
    shutil.copy(ROOT / "docs" / "CARTA-AUTORIZACION-Y-ALCANCE.md", SITE / "carta-autorizacion.md")
    for lang in ("en", "es"):
        informe.pdf(informe.html_informe(ROOT, lang), SITE / f"informe-{lang}.pdf")
        (SITE / f"informe-{lang}.html").unlink(missing_ok=True)
        shutil.copy(SITE / f"informe-{lang}.pdf", ROOT / "docs" / f"informe-{lang}.pdf")
    (SITE / "index.html").write_text(page("en"), encoding="utf-8")
    (SITE / "es" / "index.html").write_text(page("es"), encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + "".join(f"<url><loc>{URL}{p}</loc></url>" for p in ("/", "/es/")) + "</urlset>\n", encoding="utf-8")
    print("site/ listo:", sum(1 for _ in SITE.rglob("*") if _.is_file()), "archivos")


if __name__ == "__main__":
    main()
    import seo  # SEO: og/twitter/JSON-LD que falten (scripts/seo.py)
    print("SEO completado en", seo.completar(ROOT), "páginas")
