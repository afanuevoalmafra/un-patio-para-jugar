# Un patio para jugar. Un barrio con vida.

Web de la propuesta de la asociación de familias del alumnado de la EEI Nuevo Almafrá (Elda). HTML, CSS y JavaScript sin dependencias, cookies ni recursos de terceros.

Publicada en https://afanuevoalmafra.github.io/un-patio-para-jugar/

## Ver en local

Abre `index.html`, o sirve la carpeta con `python -m http.server 8765 --bind 127.0.0.1`.

## Actualizar imágenes, folleto y vídeo

Necesita Python con Pillow y PyMuPDF.

    python herramientas/imagenes.py CARPETA_DE_RENDERS
    python herramientas/documentos.py CARPETA_DE_ENTREGABLES
    python herramientas/comprobar.py

Los planos de «Explora la propuesta» se rehacen con `herramientas/planos.py`, que escribe las posiciones de los puntos en porcentaje: son los `--x` y `--y` de `index.html`.

Al cambiar `estilo.css` o `web.js`, sube el número de `?v=` en los HTML para que nadie vea la versión antigua guardada.

## Licencias

Créditos en `creditos.html`. Fira Sans: SIL Open Font License 1.1, en `fuentes/LICENCIA-OFL.txt`.
