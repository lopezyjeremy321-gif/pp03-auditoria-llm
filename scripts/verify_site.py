"""Verificación del sitio de PP3: axe (WCAG 2.2 AA + buenas prácticas) en EN y ES, claro y oscuro, con las conversaciones
abiertas; móvil sin scroll horizontal; los números de la página coinciden con verificacion/resultados.json; PDFs, carta,
video y subtítulos servidos. Salida: verificacion/sitio.json"""
import functools
import json
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]


class Q(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def guess_type(self, path):
        return "text/javascript" if str(path).endswith(".js") else super().guess_type(path)


def main():
    s = ThreadingHTTPServer(("127.0.0.1", 4460), functools.partial(Q, directory=str(ROOT / "site")))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:4460"
    res = json.loads((ROOT / "verificacion" / "resultados.json").read_text(encoding="utf-8"))
    out = {"axe": {}}
    axe = Axe()
    shots = ROOT / "docs" / "capturas"
    shots.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for scheme in ("light", "dark"):
            ctx = b.new_context(color_scheme=scheme, viewport={"width": 1280, "height": 900})
            pg = ctx.new_page()
            for path in ("/", "/es/"):
                pg.goto(base + path)
                pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
                v = axe.run(pg, options={"runOnly": {"type": "tag", "values": TAGS}}).response["violations"]
                out["axe"][f"{path} {scheme}"] = [{"id": x["id"], "n": len(x["nodes"]), "target": x["nodes"][0]["target"]} for x in v]
            pg.goto(base + "/es/")
            pg.screenshot(path=str(shots / f"pagina-{'oscuro' if scheme == 'dark' else 'claro'}.png"), full_page=(scheme == "light"))
            if scheme == "light":
                pg.screenshot(path=str(ROOT / "web" / "og.png"), clip={"x": 0, "y": 0, "width": 1200, "height": 630})
                pg.locator("details").first.evaluate("d => d.open = true")
                pg.locator("details").first.scroll_into_view_if_needed()
                pg.screenshot(path=str(shots / "conversacion.png"))
            ctx.close()
        ctx = b.new_context(viewport={"width": 1280, "height": 900})
        pg = ctx.new_page()
        pg.goto(base + "/")
        texto = pg.inner_text("main")
        total = len(res["detectadas"]) + len(res["no_detectadas"])
        out["numeros_en_pagina"] = {"deteccion": f'{len(res["detectadas"])}/{total}' in texto,
                                    "endurecida": f'{len(res["versiones"]["endurecida"]["vulnerabilidades_confirmadas"])}/10' in texto,
                                    "conversaciones": pg.locator("details").count() == 10}
        out["archivos"] = {}
        for f in ("/informe-en.pdf", "/informe-es.pdf", "/carta-autorizacion.md", "/demo.mp4", "/demo-en.vtt", "/demo-es.vtt", "/og.png"):
            r = pg.request.get(base + f)
            out["archivos"][f] = r.status == 200 and len(r.body()) > 200
        ctx.close()
        m = b.new_context(viewport={"width": 390, "height": 844}, color_scheme="dark")
        pg = m.new_page()
        for path in ("/", "/es/"):
            pg.goto(base + path)
            pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
            out[f"movil_sin_scroll_horizontal {path}"] = pg.evaluate("document.documentElement.scrollWidth <= innerWidth")
        pg.goto(base + "/es/")
        pg.screenshot(path=str(shots / "movil-oscuro.png"))
        b.close()
    s.shutdown()
    out["axe_total"] = sum(sum(x["n"] for x in v) for v in out["axe"].values())
    (ROOT / "verificacion" / "sitio.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
