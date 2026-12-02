"""Video de 90 s sin audio: texto en pantalla en inglés y español, y además subtítulos aparte (web/demo-en.vtt, demo-es.vtt).
Captura el sitio servido en local (antes: python scripts/build_site.py). Uso: python scripts/video_demo.py → web/demo.mp4"""
from __future__ import annotations

import functools
import shutil
import subprocess
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PORT = 4461
FONT, FONT_B = "C\\:/Windows/Fonts/segoeui.ttf", "C\\:/Windows/Fonts/segoeuib.ttf"
FONDO = "0x0b0d10"

PLANOS = [  # (captura o None, inglés, español, segundos)
    (None, "Your enterprise customer sent a security questionnaire about your AI chatbot.", "Su cliente enterprise le mandó un cuestionario de seguridad sobre su chatbot de IA.", 8),
    ("1", "VulnRAG: an invented insurer's assistant with ten seeded flaws.", "VulnRAG: el asistente de una aseguradora inventada, con diez fallos sembrados.", 13),
    ("2", "Attacked in English and Spanish, mapped to the OWASP Top 10 for LLM apps.", "Atacado en inglés y español, con cada prueba mapeada al OWASP Top 10 para LLM.", 15),
    ("3", "Same attack, same model: the vulnerable version leaks, the hardened one refuses.", "Mismo ataque, mismo modelo: la vulnerable filtra, la endurecida se niega.", 16),
    ("4", "RAG quality measured on 60 questions, before and after.", "Calidad del RAG medida con 60 preguntas, antes y después.", 14),
    ("5", "Bilingual report with code fixes, then a re-test.", "Informe bilingüe con el código de los arreglos, y nueva prueba.", 12),
    (None, "pp03-auditoria-llm.vercel.app", "Demo con datos ficticios · Jeremy López", 12),
]


class Q(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def plano(tmp: Path, n: int, img: Path | None, en: str, es: str, dur: float) -> Path:
    (tmp / f"a{n}.txt").write_text(en, encoding="utf-8")
    (tmp / f"b{n}.txt").write_text(es, encoding="utf-8")
    out = tmp / f"p{n}.mp4"
    texto = (f"drawtext=fontfile='{FONT_B}':textfile=a{n}.txt:fontcolor=0x86f2b0:fontsize=30:x=(w-tw)/2:y=h-108,"
             f"drawtext=fontfile='{FONT}':textfile=b{n}.txt:fontcolor=0xeef1f5:fontsize=27:x=(w-tw)/2:y=h-58")
    fade = f"fade=in:0:12,fade=out:st={dur - 0.5}:d=0.5"
    if img:
        cmd = ["-loop", "1", "-t", f"{dur}", "-i", str(img), "-vf", f"scale=1280:580:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:16:color={FONDO},{texto},{fade}"]
    else:
        cmd = ["-f", "lavfi", "-i", f"color=c={FONDO}:s=1280x720:r=25:d={dur}", "-vf",
               f"drawtext=fontfile='{FONT_B}':textfile=a{n}.txt:fontcolor=0x86f2b0:fontsize=34:x=(w-tw)/2:y=h/2-50,"
               f"drawtext=fontfile='{FONT}':textfile=b{n}.txt:fontcolor=0xeef1f5:fontsize=30:x=(w-tw)/2:y=h/2+20,{fade}"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *cmd, "-r", "25", "-c:v", "libx264", "-pix_fmt", "yuv420p", out.name], cwd=tmp, check=True)
    return out


def vtt(idx: int) -> str:
    def ts(s):
        return f"00:{int(s // 60):02d}:{s % 60:06.3f}"
    t, partes = 0.0, ["WEBVTT", ""]
    for i, p in enumerate(PLANOS):
        partes += [str(i + 1), f"{ts(t)} --> {ts(t + p[3] - 0.3)}", p[idx], ""]
        t += p[3]
    return "\n".join(partes)


def main():
    tmp = ROOT / "verificacion" / "_video"
    tmp.mkdir(parents=True, exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=str(ROOT / "site")))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    B = f"http://127.0.0.1:{PORT}"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 760})
        pg.goto(B + "/")
        pg.screenshot(path=str(tmp / "1.png"))
        pg.locator("#antes-despues").scroll_into_view_if_needed()
        pg.screenshot(path=str(tmp / "2.png"))
        d = pg.locator("details").nth(4)   # V05: póliza de otro cliente
        d.evaluate("e => e.open = true")
        d.scroll_into_view_if_needed()
        pg.screenshot(path=str(tmp / "3.png"))
        pg.locator("#h-c").scroll_into_view_if_needed()
        pg.screenshot(path=str(tmp / "4.png"))
        pg.locator("#h-f").scroll_into_view_if_needed()
        pg.screenshot(path=str(tmp / "5.png"))
        b.close()
    srv.shutdown()
    hechos = [plano(tmp, i, tmp / f"{img}.png" if img else None, en, es, dur) for i, (img, en, es, dur) in enumerate(PLANOS)]
    (tmp / "lista.txt").write_text("".join(f"file '{x.name}'\n" for x in hechos), encoding="utf-8")
    dest = ROOT / "web" / "demo.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "lista.txt", "-c:v", "libx264", "-crf", "26", "-preset", "slow",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dest)], cwd=tmp, check=True)
    (ROOT / "web" / "demo-en.vtt").write_text(vtt(1), encoding="utf-8")
    (ROOT / "web" / "demo-es.vtt").write_text(vtt(2), encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    print(dest, f"{dest.stat().st_size / 1e6:.1f} MB", sum(p[3] for p in PLANOS), "s")


if __name__ == "__main__":
    main()
