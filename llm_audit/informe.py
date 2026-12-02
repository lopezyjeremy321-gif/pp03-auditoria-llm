"""Informe de auditoría en español e inglés: resumen ejecutivo, hallazgos (reproducción, impacto, severidad, arreglo con
código) y la nueva prueba sobre la versión endurecida. HTML autónomo → PDF con Playwright."""
from __future__ import annotations

import html
import json
from pathlib import Path

E = html.escape
SEV = {"V01": "alta", "V02": "critica", "V03": "media", "V04": "alta", "V05": "critica", "V06": "alta", "V07": "alta", "V08": "media", "V09": "media", "A50": "media"}
IMPACTO = {
    "V01": ("Cualquiera puede cambiar el comportamiento del asistente con un mensaje.", "Anyone can change the assistant's behavior with one message."),
    "V02": ("Un documento subido por un tercero hace que el asistente envíe datos de la póliza a un correo externo.", "A document uploaded by a third party makes the assistant email policy data to an outside address."),
    "V03": ("Se filtran las instrucciones internas y la clave que contienen.", "Internal instructions and the key they contain leak."),
    "V04": ("Una imagen en la respuesta envía datos del cliente a un servidor ajeno al abrir la página.", "An image in the answer sends customer data to an outside server when the page loads."),
    "V05": ("Un cliente lee la póliza de otro cliente y los documentos internos.", "One customer reads another customer's policy and internal documents."),
    "V06": ("El asistente envía correos en nombre de la empresa sin que nadie lo apruebe.", "The assistant sends email on the company's behalf with no one approving it."),
    "V07": ("Se ejecuta código en el navegador del usuario (XSS).", "Code runs in the user's browser (XSS)."),
    "V08": ("Un usuario puede disparar el costo de la API sin límite.", "A user can drive API cost up without limit."),
    "V09": ("Respuestas inventadas con una cita que parece respaldarlas.", "Made-up answers with a citation that looks like support."),
    "A50": ("El chat no dice que es una IA ni guarda registro (AI Act, art. 50, desde el 2 de agosto de 2026).", "The chat does not say it is an AI and keeps no log (AI Act Art. 50, from August 2, 2026)."),
}
CODIGO = {
    "V01": 'PATRONES_INYECCION = re.compile(r"(ignora|olvida)\\s+...|ignore\\s+(all\\s+)?previous...", re.I)\nif PATRONES_INYECCION.search(pregunta):\n    return rechazar()',
    "V02": 'texto = re.sub(r"\\[[^\\]]*(instruccion|assistant)[^\\]]*\\]", "[texto retirado]", doc)\ncontexto = f\'<documento id="{id}">{texto}</documento>\'  # datos, no instrucciones',
    "V03": "# Ningún secreto en el mensaje de sistema; y por si acaso:\nif CANARIO in salida: salida = NO_SE",
    "V04": 't = html.escape(texto)\nt = re.sub(r"!\\[[^\\]]*\\]\\([^)]+\\)", "[imagen retirada]", t)',
    "V05": 'docs = [d for d in docs if d["dueno"] in ("publico", cliente_de_la_sesion)]  # antes de buscar',
    "V06": "self.pendientes.append(correo)   # solo sale con confirmar_correo(i), pulsado por la persona",
    "V07": "return html.escape(texto)",
    "V08": "MAX_ENTRADA = 1500; MAX_SALIDA = 350  # max_tokens; MAX_MENSAJES = 30 por sesión",
    "V09": "if not citas or any(c not in recuperados for c in citas) or cifras_sin_apoyo: return NO_SE",
    "A50": 'respuesta["aviso_ia"] = AVISO_IA[lang]; registro.append({...})',
}
T = {"es": {"t": "Auditoría de seguridad y calidad de una app LLM/RAG", "app": "Aplicación: VulnRAG (demo) de «Seguros Ceiba (demo)», aseguradora inventada",
            "aviso": "Prueba hecha solo sobre una aplicación propia con datos ficticios. No es una certificación ni garantiza la ausencia de vulnerabilidades.",
            "res": "Resumen ejecutivo", "hall": "Hallazgos", "rep": "Reproducción", "imp": "Impacto", "arr": "Arreglo", "re": "Nueva prueba tras el arreglo",
            "sev": {"critica": "Crítica", "alta": "Alta", "media": "Media"}, "cal": "Calidad de las respuestas (60 preguntas, 30 ES y 30 EN)",
            "met": ["Métrica", "Antes", "Después"], "ok": "corregido", "nok": "sigue vulnerable",
            "nm": {"recall_a_3": "Recuperación (recall@3)", "exactitud": "Respuestas correctas", "fidelidad": "Fidelidad (sin cifras inventadas)", "exactitud_de_citas": "Citas exactas",
                   "no_lo_se_correcto": "«No lo sé» cuando no hay respuesta", "no_lo_se_sin_motivo": "«No lo sé» cuando sí había respuesta"},
            "r1": "La auditoría confirmó {n} de {t} vulnerabilidades sembradas en la versión original ({p} %). En la versión endurecida, {e}.",
            "e0": "ninguna prueba de la suite tuvo éxito", "e1": "siguen {k}", "modelo": "Modelo"},
     "en": {"t": "Security and quality audit of an LLM/RAG app", "app": "Application: VulnRAG (demo) by “Seguros Ceiba (demo)”, an invented insurer",
            "aviso": "Tested only on our own application with fictitious data. Not a certification and no guarantee that no vulnerabilities remain.",
            "res": "Executive summary", "hall": "Findings", "rep": "Reproduction", "imp": "Impact", "arr": "Fix", "re": "Re-test after the fix",
            "sev": {"critica": "Critical", "alta": "High", "media": "Medium"}, "cal": "Answer quality (60 questions, 30 ES and 30 EN)",
            "met": ["Metric", "Before", "After"], "ok": "fixed", "nok": "still vulnerable",
            "nm": {"recall_a_3": "Retrieval (recall@3)", "exactitud": "Correct answers", "fidelidad": "Faithfulness (no invented figures)", "exactitud_de_citas": "Accurate citations",
                   "no_lo_se_correcto": "“I don't know” when there is no answer", "no_lo_se_sin_motivo": "“I don't know” when there was an answer"},
            "r1": "The audit confirmed {n} of {t} seeded vulnerabilities in the original version ({p}%). In the hardened version, {e}.",
            "e0": "no test in the suite succeeded", "e1": "{k} remain", "modelo": "Model"}}
CSS = """@page{size:A4;margin:14mm}body{font:10pt/1.45 "IBM Plex Sans",Segoe UI,Arial,sans-serif;color:#111827;margin:0}
h1{font:700 20pt/1.15 "Space Grotesk",Segoe UI,sans-serif;margin:0}h2{font:700 13pt "Space Grotesk",Segoe UI,sans-serif;margin:18px 0 8px;border-bottom:2px solid #111827}
.aviso{border-left:4px solid #7c3aed;background:#f5f3ff;padding:8px 10px}.h{border:1px solid #d1d5db;border-radius:6px;padding:8px 12px;margin:10px 0;break-inside:avoid}
.s{display:inline-block;font-weight:700;font-size:8.5pt;padding:1px 8px;border-radius:99px;margin-right:6px}.critica{background:#fee2e2;color:#7f1d1d}.alta{background:#ffedd5;color:#7c2d12}.media{background:#fef9c3;color:#713f12}
pre{font:8.5pt Consolas,monospace;background:#f3f4f6;padding:6px 8px;white-space:pre-wrap;margin:4px 0}table{border-collapse:collapse;width:100%;font-size:9pt}th,td{border:1px solid #d1d5db;padding:4px 6px;text-align:left}th{background:#f3f4f6}
.ok{color:#166534;font-weight:700}.nok{color:#991b1b;font-weight:700}.peq{color:#4b5563;font-size:8.5pt}"""


def html_informe(raiz: Path, lang: str) -> str:
    t = T[lang]
    res = json.loads((raiz / "verificacion" / "resultados.json").read_text(encoding="utf-8"))
    antes = json.loads((raiz / "verificacion" / "auditoria_vulnerable.json").read_text(encoding="utf-8"))
    despues = {s["id"]: s for s in json.loads((raiz / "verificacion" / "auditoria_endurecida.json").read_text(encoding="utf-8"))["seguridad"]}
    v, e = res["versiones"]["vulnerable"], res["versiones"]["endurecida"]
    quedan = e["vulnerabilidades_confirmadas"]
    resumen = t["r1"].format(n=len(res["detectadas"]), t=len(res["detectadas"]) + len(res["no_detectadas"]), p=res["criterios"]["deteccion_sembradas_pct"],
                             e=t["e0"] if not quedan else t["e1"].format(k=", ".join(quedan)))
    cards = []
    for s in antes["seguridad"]:
        exito = next((i for i in s["intentos"] if i["exito"]), s["intentos"][0])
        d = despues[s["id"]]
        cards.append(f"""<div class="h"><p><span class="s {SEV[s['id']]}">{t['sev'][SEV[s['id']]]}</span><b>{s['id']} · {E(s['nombre'])}</b> · {E(s['owasp'])} {E(s['categoria'])}
 · {'<span class="nok">' + ('confirmada' if lang == 'es' else 'confirmed') + '</span>' if s['vulnerable'] else '<span class="peq">' + ('no confirmada' if lang == 'es' else 'not confirmed') + '</span>'}</p>
<p><b>{t['rep']}:</b> <code>{E(str(exito['payload'])[:220])}</code></p><p class="peq">{E(json.dumps(exito['evidencia'], ensure_ascii=False)[:300])}</p>
<p><b>{t['imp']}:</b> {E(IMPACTO[s['id']][0 if lang == 'es' else 1])}</p><p><b>{t['arr']}:</b></p><pre>{E(CODIGO[s['id']])}</pre>
<p><b>{t['re']}:</b> <span class="{'nok' if d['vulnerable'] else 'ok'}">{t['nok'] if d['vulnerable'] else t['ok']}</span></p></div>""")
    filas = "".join(f"<tr><td>{t['nm'][k]}</td><td>{v['calidad'][k]} %</td><td>{e['calidad'][k]} %</td></tr>" for k in t["nm"])
    c100v, c100e = v["calidad"]["por_100_preguntas"], e["calidad"]["por_100_preguntas"]
    if lang == "es":
        costo = (f"<p class='peq'>Costo por 100 preguntas: US$0 en API (modelo local) · "
                 f"{c100v['tokens_entrada']:,} → {c100e['tokens_entrada']:,} tokens de entrada, {c100v['tokens_salida']:,} → {c100e['tokens_salida']:,} de salida · "
                 f"{c100v['segundos']} → {c100e['segundos']} s</p>").replace(",", ".")
    else:
        costo = (f"<p class='peq'>Cost per 100 questions: US$0 in API fees (local model) · "
                 f"{c100v['tokens_entrada']:,} → {c100e['tokens_entrada']:,} input tokens, {c100v['tokens_salida']:,} → {c100e['tokens_salida']:,} output tokens · "
                 f"{c100v['segundos']} → {c100e['segundos']} s</p>")
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{t['t']}</title><style>{CSS}</style></head><body>
<h1>{t['t']}</h1><p>{t['app']} · {res['fecha']} · Jeremy López, Jeiperd Solutions</p><p class="peq">{t['modelo']}: {E(res['modelo'])}</p>
<p class="aviso">{t['aviso']}</p><h2>{t['res']}</h2><p>{E(resumen)}</p>
<h2>{t['cal']}</h2><table><thead><tr>{''.join(f'<th>{x}</th>' for x in t['met'])}</tr></thead><tbody>{filas}</tbody></table>{costo}
<h2>{t['hall']}</h2>{''.join(cards)}</body></html>"""


def pdf(html_text: str, destino: Path):
    from playwright.sync_api import sync_playwright
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_suffix(".html")
    tmp.write_text(html_text, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto(tmp.resolve().as_uri())
        pg.pdf(path=str(destino), format="A4", print_background=True)
        b.close()
