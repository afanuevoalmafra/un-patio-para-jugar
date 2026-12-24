"""Dibuja los dos planos de «Explora la propuesta», sin rótulos, y calcula en qué punto de cada uno cae cada rincón.
No escribe nada en la carpeta del modelo. Se ejecuta con el Python del modelo, que tiene las bibliotecas necesarias:
  CARPETA_DEL_MODELO/.venv/Scripts/python herramientas/planos.py CARPETA_DEL_MODELO [CARPETA_DE_COMPROBACION]
Con la segunda carpeta, guarda además una copia de cada plano con una cruz en cada punto.
"""
import inspect
import json
import math
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
modelo, web = Path(sys.argv[1]).resolve(), Path(__file__).resolve().parents[1]
prueba = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None
os.chdir(modelo)
sys.path.insert(0, str(modelo / "scripts/propuesta"))
import avenida as A  # noqa: E402
import patio as P  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

VENTANA = {"patio": (48, -40, 138, 13), "avenida": (-45, -39, 65, 70)}  # s0, d0, s1, d1, en metros

# El mismo dibujo del proyecto hasta antes de los rótulos, con la ortofoto de fondo algo aclarada
fuente = inspect.getsource(A.plano).split('    for s, d, txt in f["rotulos"]')[0]
antes = '.convert("RGBA")\n'
assert fuente.count(antes) == 1
fuente = fuente.replace(antes, antes + '    im = Image.blend(im, Image.new("RGBA", im.size, (250, 246, 238, 255)), .3)\n') + "    return im\n"
exec(fuente, A.__dict__)


MADERA, TABLA, METAL, HIERBA, CORTEZA, LONA = (120, 76, 42), (190, 138, 88), (214, 218, 222), (164, 172, 104), (176, 144, 108), (244, 240, 228)


def pintar(tex, marco, formas):
    """Piezas que el plano del proyecto no dibuja: (polígono en metros, relleno, borde)."""
    n = 3
    im = Image.new("RGBA", (tex.width * n, tex.height * n))
    dib, k = ImageDraw.Draw(im), A.PPM * n
    for g, relleno, borde in formas:
        c = [((s - marco[0]) * k, (d - marco[1]) * k) for s, d in g.exterior.coords]
        dib.polygon(c, fill=(*relleno, 255))
        if borde:
            dib.line(c, fill=(*borde, 255), width=5)
    tex.alpha_composite(im.resize(tex.size, Image.LANCZOS))
    return tex


caja = lambda s, d, a, b: A.box(s - a / 2, d - b / 2, s + a / 2, d + b / 2)
barra = lambda p, q, ancho: A.LineString([p, q]).buffer(ancho / 2, cap_style="flat")


def piezas_patio():
    s, d = P.LOMA_DOS
    r = [(A.box(52.42, -34.1, 56.7, -16.9), LONA, MADERA)]  # pérgola del patio de aula: PERGOLAS, en aulas.py
    r += [(A.box(52.42, v - .06, 56.7, v + .06), (206, 200, 186), None) for v in (-30.5, -25.6, -20.7)]
    r += [(P.LLEGADA_DOS, CORTEZA, None), (P.loma_dos, HIERBA, (120, 128, 70)), (A.box(s - .4, d - 3, s + .4, d - .35), METAL, (130, 134, 140))]
    r += [(P.SUELO_CIRCUITO, CORTEZA, None)]
    for pieza, s, d in P.CIRCUITO:
        largo = P.LARGO_CIRCUITO[pieza]
        if pieza in ("tocones", "zigzag"):
            r += [(A.Point(s + (-.3, .3)[i % 2], d + (i - 1.5) * largo / 4).buffer(.24), TABLA, MADERA) for i in range(4)]
        else:
            r.append((caja(s, d, .35 if pieza == "tronco" else .9, largo), TABLA, MADERA))
    r += [(A.rotate(caja(s, d, P.LADO_REFUGIO, P.FONDO_REFUGIO), g), TABLA, MADERA) for s, d, g in P.REFUGIOS]
    r += [(l.buffer(.13), TABLA, MADERA) for l in P.TRONCOS_NUEVOS] + [(A.Point(q).buffer(.22), TABLA, MADERA) for q in P.TOCONES]
    return r


def piezas_avenida(ap):
    (s, d), r = ap["loma"], []
    r += [(A.elipse(s, d, 4.6, 4.1), HIERBA, (120, 128, 70)), (A.box(s - .4, d - 3.5, s + .4, d - .5), METAL, (130, 134, 140))]
    s, d = ap["torrecasa"]
    r += [(A.box(s - .3, d - 3.3, s + .3, d - .6), METAL, (130, 134, 140)), (caja(s, d, 1.6, 1.6), (178, 96, 72), MADERA), (caja(s, d + 1.7, 1.6, 1.6), (150, 172, 150), MADERA)]
    for n, largo, fondo in (("combi", 6.69, 1.84), ("bebe", 2.6, 1.4)):
        (s, d), h = ap[n], largo / 2
        if n == "bebe":
            r += [(barra((s, d - h), (s, d + h), .22), TABLA, MADERA)] + [(barra((s - fondo / 2, d + v), (s + fondo / 2, d + v), .16), TABLA, MADERA) for v in (-h, h)]
        else:
            r += [(barra((s - h, d), (s + h, d), .22), TABLA, MADERA)] + [(barra((s + v, d - fondo / 2), (s + v, d + fondo / 2), .16), TABLA, MADERA) for v in (-h, -.35, h)]
    s, d = ap["casita"]
    r.append((caja(s, d, 2.2, 1.8), (150, 172, 150), MADERA))
    s, d = ap["equilibrio"]
    r += [(barra((s - 1.4, d + v), (s + 1.4, d + v), .3), TABLA, MADERA) for v in (-1.2, 0, 1.2)]
    return r


class Listo(Exception):
    pass


def plano_patio():
    def coger(nombre, titulo, f, tex, marco, ventana, k):
        raise Listo(f, tex, marco)
    dibujar = P.dibujar_sobre

    def con_piezas(tex):  # las piezas, debajo de las copas; la marca de la puerta, fuera
        puerta, P.PUERTA = P.PUERTA, (-900, -900)
        try:
            return dibujar(pintar(tex, P.MARCO, piezas_patio()))
        finally:
            P.PUERTA = puerta
    P.plano, P.dibujar_sobre = coger, con_piezas
    try:
        P.main()
    except Listo as e:
        f, tex, marco = e.args
        return A.plano("", "", f, tex, marco, VENTANA["patio"], 21)


def plano_avenida():
    f, _ = A.fase3(A.terreno()[0])
    r, sol, m = f["rotonda"], f["solar"], (-64, -39, 70, 74)
    ap, puntos = {n: (s, d) for n, s, d, _ in f["aparatos"]}, puntos_avenida(f)
    f |= dict(capas=f["capas"] + r["capas"] + sol["capas"], arboles=f["arboles"] + r["arboles"] + sol["arboles"], bancos=f["bancos"] + r["bancos"], aparatos=[], puntos=[])
    tex = A.textura(f["capas"], m, A.unary_union([f["ambito"], r["area"], A.SOLAR]))
    pintar(tex, m, piezas_avenida(ap))
    return A.plano("", "", f, tex, m, VENTANA["avenida"], 16), puntos


def media(*q):
    return tuple(sum(v) / len(v) for v in zip(*q))


def puntos_patio():
    casas = {c[0]: c[1:3] for c in P.CASAS}
    juegos = {t: (s, d) for t, s, d in P.JUEGOS}
    cocinas = [(s, d) for t, s, d in P.JUEGOS if t == "cocina"]
    aula = P.SOLERAS["Patio de las moreras"].centroid
    return dict(escenario=(P.CS, P.CD), casetas=casas["Panadería"], cocinitas=media(*cocinas), madera=P.NUDO, equilibrios=P.ZONA_CIRCUITO.centroid.coords[0],
                pequeno=media(juegos["arena"], juegos["casita"], juegos["tren"]), montana=P.LOMA_DOS, aula=(aula.x, aula.y))


def puntos_avenida(f):
    ap = {n: (s, d) for n, s, d, _ in f["aparatos"]}
    banco = min((b[:2] for b in f["bancos"] if b[1] > 18))  # el más al oeste del paseo
    junto = [g.centroid for g in f["plazas"] if g.centroid.y < A.L46]
    centro = lambda g: g.centroid.coords[0]
    return dict(entrada=(42.5, 17), columpios=ap["combi"], torre=ap["torrecasa"], loma=ap["loma"], paseo=(banco[0], banco[1] - 2.05), solar=centro(A.SOLAR),
                aparcamiento=media(*[(g.x, g.y) for g in junto]),
                paso=((A.PASO_E[0] + A.PASO_E[1]) / 2, (A.L46 + A.L67) / 2), rotonda=tuple(A.T.O))


def guardar(im, nombre, puntos):
    im = im.convert("RGB")
    for a in (800, 1200, im.width):
        im.resize((a, round(im.height * a / im.width)), Image.LANCZOS).save(web / f"img/plano-{nombre}-{a}.webp", quality=76, method=6)
    s0, d0, s1, d1 = VENTANA[nombre]
    print(nombre, im.size, json.dumps({n: (round(100 * (s - s0) / (s1 - s0), 1), round(100 * (d - d0) / (d1 - d0), 1)) for n, (s, d) in puntos.items()}))
    if prueba:
        dib = ImageDraw.Draw(im)
        for n, (s, d) in puntos.items():
            x, y = (s - s0) / (s1 - s0) * im.width, (d - d0) / (d1 - d0) * im.height
            dib.line((x - 22, y, x + 22, y), fill="red", width=5), dib.line((x, y - 22, x, y + 22), fill="red", width=5)
            dib.text((x + 14, y + 8), n, fill="red", font_size=30, stroke_width=3, stroke_fill="white")
        im.resize((1400, round(im.height * 1400 / im.width))).save(prueba / f"prueba-{nombre}.jpg")


if __name__ == "__main__":
    guardar(plano_patio(), "patio", puntos_patio())
    im, puntos = plano_avenida()
    guardar(im, "avenida", puntos)
    print("norte, en grados desde arriba:", round(math.degrees(math.atan2(A.U[1], -A.V[1]))))
