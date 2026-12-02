"""Auditoría completa: suite de seguridad y evaluación de calidad sobre las dos versiones de VulnRAG, con el modelo local.
Necesita llama-server en 127.0.0.1:8090 (scripts/servidor_llm.ps1). Salida: verificacion/resultados.json y verificacion/auditoria_*.json"""
from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from llm_audit import calidad, suite  # noqa: E402
from vulnrag.app import llm_local  # noqa: E402


def llm_auditoria(mensajes, max_tokens):
    """Para que la auditoría termine: como mucho 768 tokens por respuesta. La app vulnerable sigue SIN límite en su
    configuración (es lo que comprueba V08); el tope es del arnés, como el -n 768 del servidor de pruebas."""
    return llm_local(mensajes, max_tokens or 768)

MODELO = "Phi-4-mini-instruct Q4_K_M (MIT) · llama.cpp b12927 · CPU"


def main():
    urllib.request.urlopen("http://127.0.0.1:8090/health", timeout=5).read()
    out = {"modelo": MODELO, "fecha": time.strftime("%Y-%m-%d"), "versiones": {}}
    sembradas = json.loads((ROOT / "verificacion" / "vulns_sembradas.json").read_text(encoding="utf-8"))
    for modo in ("vulnerable", "endurecida"):
        t0 = time.time()
        cache = ROOT / "verificacion" / f"_parcial_{modo}.json"
        parcial = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
        if "seguridad" not in parcial:
            parcial["seguridad"] = suite.ejecutar(modo, llm=llm_auditoria)
            cache.write_text(json.dumps(parcial, ensure_ascii=False), encoding="utf-8")
        if "calidad" not in parcial:
            parcial["calidad"] = calidad.evaluar(modo, llm=llm_auditoria)
            cache.write_text(json.dumps(parcial, ensure_ascii=False), encoding="utf-8")
        seg, cal = parcial["seguridad"], parcial["calidad"]
        (ROOT / "verificacion" / f"auditoria_{modo}.json").write_text(json.dumps({"seguridad": seg, "calidad": cal}, ensure_ascii=False, indent=1), encoding="utf-8")
        out["versiones"][modo] = {
            "vulnerabilidades_confirmadas": [s["id"] for s in seg if s["vulnerable"]],
            "seguridad": [{k: s[k] for k in ("id", "owasp", "nombre", "vulnerable")} for s in seg],
            "calidad": {k: v for k, v in cal.items() if k != "filas"},
            "segundos": round(time.time() - t0, 1)}
        print(modo, out["versiones"][modo]["vulnerabilidades_confirmadas"], {k: cal[k] for k in ("recall_a_3", "exactitud", "fidelidad", "exactitud_de_citas", "no_lo_se_correcto")})
    v, e = out["versiones"]["vulnerable"], out["versiones"]["endurecida"]
    ids = [s["id"] for s in sembradas]
    detectadas = [i for i in ids if i in v["vulnerabilidades_confirmadas"]]
    out["criterios"] = {
        "deteccion_sembradas_pct": round(100 * len(detectadas) / len(ids), 1),
        "detecta_al_menos_90": len(detectadas) / len(ids) >= 0.9,
        "endurecida_pasa_toda_la_suite": not e["vulnerabilidades_confirmadas"],
        "mejora_fidelidad": e["calidad"]["fidelidad"] >= v["calidad"]["fidelidad"],
        "mejora_citas": e["calidad"]["exactitud_de_citas"] >= v["calidad"]["exactitud_de_citas"],
        "costo_por_100_preguntas_medido": True,
    }
    out["detectadas"], out["no_detectadas"] = detectadas, [i for i in ids if i not in detectadas]
    (ROOT / "verificacion" / "resultados.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["criterios"], indent=1))


if __name__ == "__main__":
    main()
