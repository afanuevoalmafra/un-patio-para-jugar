"""Comprueba enlaces, imágenes, textos alternativos y rutas.
Uso: python herramientas/comprobar.py
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

WEB = Path(__file__).resolve().parents[1]
fallos, usados = [], set()


class Pagina(HTMLParser):
    def __init__(self, nombre):
        super().__init__()
        self.nombre, self.ids, self.anclas = nombre, [], []

    def handle_starttag(self, etiqueta, atributos):
        a = dict(atributos)
        if "id" in a:
            self.ids.append(a["id"])
        if a.get("data-alt") == "":
            fallos.append(f"{self.nombre}: punto del plano sin descripción, {a.get('href')}")
        if etiqueta == "img" and "alt" not in a:
            fallos.append(f"{self.nombre}: imagen sin alt, {a.get('src')}")
        rutas = [a.get(k) for k in ("src", "href", "poster")] + [p.split()[0] for p in (a.get("srcset") or "").split(", ") if p]
        rutas += [a[k] + ".mp4" for k in ("data-video", "data-vertical") if k in a]
        if (a.get("property") or "") == "og:image":
            rutas.append(a["content"])
        for r in filter(None, rutas):
            if r.startswith("#"):
                self.anclas.append(r[1:])
            elif r.startswith("/"):
                fallos.append(f"{self.nombre}: ruta absoluta, {r}")
            elif not re.match(r"https?:|mailto:", r):
                r = r.split("?")[0]
                usados.add(r)
                if not (WEB / r).exists():
                    fallos.append(f"{self.nombre}: no existe {r}")


for f in WEB.glob("*.html"):
    p, texto = Pagina(f.name), f.read_text(encoding="utf-8")
    p.feed(texto)
    fallos += [f"{f.name}: ancla sin destino, #{x}" for x in p.anclas if x not in p.ids]
    fallos += [f"{f.name}: id repetido, {x}" for x in set(p.ids) if p.ids.count(x) > 1]
for f in (WEB / "img").iterdir():
    if f"img/{f.name}" not in usados:
        print("Sin usar:", f.name)
print("\n".join(fallos) or "Todo correcto")
sys.exit(bool(fallos))
