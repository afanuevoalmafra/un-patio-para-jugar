"""Copia las animaciones y hace su imagen fija en WebP. Solo las que la web ya usa.
Uso: python herramientas/animaciones.py CARPETA_DE_ANIMACIONES
"""
import shutil
import sys
from pathlib import Path

from PIL import Image

ORIGEN, DESTINO = Path(sys.argv[1]), Path(__file__).resolve().parents[1] / "animaciones"
for v in sorted(DESTINO.glob("*.mp4")):
    n = v.stem.replace("-", "_")
    shutil.copyfile(ORIGEN / f"{n}.mp4", v)
    with Image.open(ORIGEN / f"{n}_cartel.jpg") as m:
        m.convert("RGB").save(v.with_suffix(".webp"), quality=72, method=6)
        print(f"{v.name}: {v.stat().st_size / 1e6:.1f} MB, imagen fija de {m.width} x {m.height}")
