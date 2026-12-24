"""Copia el folleto, con las imágenes a menor resolución; el cartel, tal cual; y el vídeo, con el índice al principio para que empiece antes.
Uso: python herramientas/documentos.py CARPETA_DE_ENTREGABLES [folleto] [cartel] [video]
"""
import io
import struct
import sys
from pathlib import Path

import pymupdf
from PIL import Image

ORIGEN = Path(sys.argv[1])
WEB = Path(__file__).resolve().parents[1]


def folleto():
    d = pymupdf.open(ORIGEN / "folleto/folleto_almafra.pdf")
    vistas = set()
    for pag in d:
        for x in pag.get_images():
            if x[0] in vistas or x[8] != "DCTDecode":
                continue
            vistas.add(x[0])
            im = Image.open(io.BytesIO(d.xref_stream_raw(x[0]))).convert("RGB")
            if im.width > 1700:
                im = im.resize((1700, round(im.height * 1700 / im.width)), Image.LANCZOS)
            b = io.BytesIO()
            im.save(b, "JPEG", quality=78, optimize=True)
            d.update_stream(x[0], b.getvalue(), compress=False)
            for clave, valor in (("Filter", "/DCTDecode"), ("Width", str(im.width)), ("Height", str(im.height)), ("ColorSpace", "/DeviceRGB"), ("DecodeParms", "null")):
                d.xref_set_key(x[0], clave, valor)
    d.save(WEB / "folleto/folleto-almafra.pdf", garbage=4, deflate=True)
    p = d[0].get_pixmap(dpi=96)
    im = Image.frombytes("RGB", (p.width, p.height), p.samples)
    im.resize((1100, round(im.height * 1100 / im.width)), Image.LANCZOS).save(WEB / "img/folleto.webp", quality=80)


def cartel():
    (WEB / "folleto/cartel-almafra-a4.pdf").write_bytes((ORIGEN / "cartel/cartel_almafra_A4.pdf").read_bytes())


def cajas(b, i, fin):
    while i < fin:
        n = struct.unpack(">I", b[i:i + 4])[0]
        cab = 8
        if n == 1:
            n, cab = struct.unpack(">Q", b[i + 8:i + 16])[0], 16
        yield bytes(b[i + 4:i + 8]), i, i + cab, i + n
        i += n


def correr(b, ini, fin, salto):
    """Suma el salto a las posiciones de los fragmentos."""
    for tipo, _, dentro, f in cajas(b, ini, fin):
        if tipo in (b"trak", b"mdia", b"minf", b"stbl"):
            correr(b, dentro, f, salto)
        elif tipo in (b"stco", b"co64"):
            formato, t = (">I", 4) if tipo == b"stco" else (">Q", 8)
            for k in range(struct.unpack(">I", b[dentro + 4:dentro + 8])[0]):
                p = dentro + 8 + k * t
                b[p:p + t] = struct.pack(formato, struct.unpack(formato, b[p:p + t])[0] + salto)


def video():
    b = (ORIGEN / "almafra_video_movil.mp4").read_bytes()
    partes = {t: b[i:f] for t, i, _, f in cajas(b, 0, len(b))}
    orden = [t for t, *_ in cajas(b, 0, len(b))]
    if orden.index(b"moov") > orden.index(b"mdat"):
        m = bytearray(partes[b"moov"])
        correr(m, 8, len(m), len(m))
        partes[b"moov"] = bytes(m)
        orden.remove(b"moov")
        orden.insert(1, b"moov")
    (WEB / "video/recorrido.mp4").write_bytes(b"".join(partes[t] for t in orden))



tareas = {"folleto": folleto, "cartel": cartel, "video": video}
for t in sys.argv[2:] or tareas:
    tareas[t]()
for f in ("folleto/folleto-almafra.pdf", "folleto/cartel-almafra-a4.pdf", "video/recorrido.mp4"):
    if (WEB / f).exists():
        print(f, round((WEB / f).stat().st_size / 1e6, 1), "MB")
