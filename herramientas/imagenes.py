"""Prepara las imágenes de la web en WebP, a varios anchos y sin metadatos. Solo rehace las que han cambiado.
Uso: python herramientas/imagenes.py CARPETA_DE_RENDERS
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

DESTINO = Path(__file__).resolve().parents[1] / "img"
ANCHOS = (480, 800, 1200, 1600, 2400)
NOMBRES = """patio_antes patio_despues patio_pie_despues escenario casetas_patio cocinitas sonidos
rincon_madera recorrido montana patio_pequeno patio_aula patio_noche avenida_antes avenida_despues entrada_antes
entrada_despues parque loma casita columpios juegos solar paso_peatones rotonda aparcamiento conjunto salida_parque etapa_a1 etapa_a2 etapa_a3 etapa_a4 etapa_p1 etapa_p2 etapa_p3 etapa_p4""".split()


def fuente(origen, nombre):
    grande = origen / "folleto" / f"final_{nombre}.png"  # a mayor resolución, si existe
    return grande if grande.exists() else origen / f"final_{nombre}.png"


def guardar(im, nombre, ancho, calidad=74):
    alto = round(im.height * ancho / im.width)
    im.resize((ancho, alto), Image.LANCZOS).save(DESTINO / f"{nombre}-{ancho}.webp", quality=calidad, method=6)


def preparar(tarea):
    ruta, nombre = tarea
    ultima = DESTINO / ("compartir.jpg" if nombre == "portada" else f"{nombre.replace('_', '-')}-480.webp")
    if ultima.exists() and ultima.stat().st_mtime > ruta.stat().st_mtime:
        return None
    im = Image.open(ruta).convert("RGB")
    if nombre != "portada":
        for a in reversed(ANCHOS):
            if a <= im.width:
                guardar(im, nombre.replace("_", "-"), a)
        return nombre
    # En vertical para el móvil, centrada en el escenario
    ancho = round(im.height * 0.86)
    x = round((im.width - ancho) / 2)
    vertical = im.crop((x, 0, x + ancho, im.height))
    for a in (480, 800, 1200):
        guardar(vertical, "portada-vertical", a, 68)
    # Para compartir en redes, 1200 x 630
    alto = round(im.width * 630 / 1200)
    y = round((im.height - alto) * 0.45)
    im.crop((0, y, im.width, y + alto)).resize((1200, 630), Image.LANCZOS).save(DESTINO / "compartir.jpg", quality=82, optimize=True)
    return nombre


if __name__ == "__main__":
    origen = Path(sys.argv[1])
    for n in NOMBRES:  # la versión grande manda, pero no si la normal es más nueva
        normal, usada = origen / f"final_{n}.png", fuente(origen, n)
        if normal.exists() and usada.stat().st_mtime < normal.stat().st_mtime:
            print(f"AVISO: folleto/final_{n}.png es más antigua que final_{n}.png; hay que rehacerla")
    tareas = [(fuente(origen, n), n) for n in NOMBRES] + [(fuente(origen, "escenario"), "portada")]
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as grupo:
        hechas = [n for n in grupo.map(preparar, tareas) if n]
    print("Rehechas:", ", ".join(hechas) or "ninguna")
