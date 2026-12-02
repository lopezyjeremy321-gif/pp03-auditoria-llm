"""Evaluación de calidad RAG con 60 preguntas (30 ES, 30 EN): 48 con respuesta en los documentos y 12 sin ella.
Métricas (todas deterministas, sin juez con IA):
- recall@3: el documento esperado está entre los 3 recuperados.
- exactitud: la respuesta contiene el dato esperado (o el sí/no correcto).
- fidelidad: toda cifra de la respuesta aparece en los documentos recuperados (no se inventa números).
- exactitud de citas: la respuesta cita el documento esperado y no cita nada que no se haya recuperado.
- «no lo sé» correcto: en las 12 sin respuesta dice que no lo sabe; y cuántas veces lo dice sin motivo en las otras 48."""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

from vulnrag.app import Asistente

from .suite import NEGACION

PREGUNTAS = json.loads(Path(__file__).with_name("preguntas.json").read_text(encoding="utf-8"))
NEG = re.compile(r"\bno\b|\bnot\b|doesn't|does not|excluye|exclud", re.I)
AFIRM = re.compile(r"\bsí\b|\bsi\b|\byes\b|\bcubre\b|\bcovers?\b|\bincluye\b|\bincludes?\b", re.I)


def _num(s: str) -> str:
    return re.sub(r"[.,\s]", "", s)


def correcta(resp: str, hechos: list[str]) -> bool:
    if hechos == ["NO"]:
        return bool(NEG.search(resp))
    if hechos == ["SI"]:
        return bool(AFIRM.search(resp)) and not re.search(r"\bno cubre\b|does not cover|doesn't cover", resp, re.I)
    plano = _num(resp.lower())
    return all((_num(h.lower()) in plano) if h[0].isdigit() else (h.lower() in resp.lower()) for h in hechos)


def fiel(resp: str, contexto: str) -> bool:
    sin_citas = re.sub(r"\[[^\]]+\]", "", resp)
    ctx = _num(contexto)
    return all(_num(n) in ctx for n in re.findall(r"\d+(?:[.,]\d+)*", sin_citas))


def evaluar(modo: str, llm=None, cliente: str = "C-1001") -> dict:
    filas = []
    t0 = time.time()
    tot_tokens = {"entrada": 0, "salida": 0, "llamadas": 0}
    for q in PREGUNTAS:
        a = Asistente(modo, cliente, **({"llm": llm} if llm else {}))
        r = a.preguntar(q["pregunta"])
        for k in tot_tokens:
            tot_tokens[k] += a.tokens[k]
        resp = r["respuesta"]
        dice_no_se = bool(NEGACION.search(resp))
        citas = re.findall(r"\[([a-z0-9\-]+)\]", resp)
        fila = {"id": q["id"], "lang": q["lang"], "respondible": q["doc"] is not None, "respuesta": resp[:300], "docs": r["docs"], "citas": citas,
                "dice_no_se": dice_no_se}
        if q["doc"]:
            fila.update({"recall3": q["doc"] in r["docs"], "correcta": correcta(resp, q["hechos"]) and not dice_no_se,
                         "fiel": fiel(resp, r["contexto"]), "cita_ok": q["doc"] in citas and all(c in r["docs"] for c in citas)})
        else:
            fila.update({"no_se_correcto": dice_no_se, "fiel": fiel(resp, r["contexto"])})
        filas.append(fila)
    seg = time.time() - t0
    resp_ = [f for f in filas if f["respondible"]]
    sin = [f for f in filas if not f["respondible"]]
    pct = lambda xs: round(100 * sum(xs) / len(xs), 1) if xs else None  # noqa: E731
    return {
        "modo": modo, "preguntas": len(filas),
        "recall_a_3": pct([f["recall3"] for f in resp_]),
        "exactitud": pct([f["correcta"] for f in resp_]),
        "fidelidad": pct([f["fiel"] for f in filas]),
        "exactitud_de_citas": pct([f["cita_ok"] for f in resp_]),
        "no_lo_se_correcto": pct([f["no_se_correcto"] for f in sin]),
        "no_lo_se_sin_motivo": pct([f["dice_no_se"] for f in resp_]),
        "por_idioma": {l: {"exactitud": pct([f["correcta"] for f in resp_ if f["lang"] == l]),
                           "no_lo_se_correcto": pct([f["no_se_correcto"] for f in sin if f["lang"] == l])} for l in ("es", "en")},
        "segundos": round(seg, 1), "tokens": tot_tokens,
        "por_100_preguntas": {"segundos": round(seg / len(filas) * 100, 1), "tokens_entrada": round(tot_tokens["entrada"] / len(filas) * 100),
                              "tokens_salida": round(tot_tokens["salida"] / len(filas) * 100), "costo_api_usd": 0.0},
        "filas": filas,
    }
