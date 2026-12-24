# Un patio para jugar. Un barrio con vida.

Web de la propuesta de la asociación de familias del alumnado de la EEI Nuevo Almafrá (Elda). HTML, CSS y JavaScript sin dependencias, cookies ni recursos de terceros.

## Ver en local

Abre `index.html`, o sirve la carpeta con `python -m http.server 8765 --bind 127.0.0.1`.

## Actualizar imágenes, folleto y vídeo

Necesita Python con Pillow y PyMuPDF.

    python herramientas/imagenes.py CARPETA_DE_RENDERS
    python herramientas/documentos.py CARPETA_DE_ENTREGABLES
    python herramientas/comprobar.py

## Pendiente antes de publicar

- [ ] Vídeo: crear `video/recorrido.mp4` con `documentos.py`, hacer `video/portada.webp` y quitar las marcas «VÍDEO» de `index.html`.
- [ ] Animaciones, si se añaden.
- [ ] Poner la dirección completa en `og:image` y añadir `og:url`, para que se vea la imagen al compartir.
- [ ] Repasar en un teléfono real.

## Licencias

Créditos en `creditos.html`. Fira Sans: SIL Open Font License 1.1, en `fuentes/LICENCIA-OFL.txt`.
