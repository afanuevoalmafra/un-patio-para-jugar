// Antes y después: el control deslizante mueve el corte entre las dos imágenes
for (const c of document.querySelectorAll('.comparar')) {
  const r = c.querySelector('input');
  const mover = () => {
    c.style.setProperty('--p', r.value + '%');
    r.setAttribute('aria-valuetext', `${r.value} % hoy, ${100 - r.value} % propuesta`);
  };
  r.addEventListener('input', mover);
  mover();
}

// Tira de rincones: flechas para quien usa ratón
for (const caja of document.querySelectorAll('.rincones')) {
  const tira = caja.querySelector('.tira'), flechas = caja.querySelector('.flechas');
  const botones = [...flechas.querySelectorAll('button')];
  const quieto = matchMedia('(prefers-reduced-motion: reduce)');
  const estado = () => {
    botones[0].disabled = tira.scrollLeft < 5;
    botones[1].disabled = tira.scrollLeft + tira.clientWidth > tira.scrollWidth - 5;
  };
  for (const b of botones) b.addEventListener('click', () => {
    const paso = tira.children[1].offsetLeft - tira.children[0].offsetLeft;
    tira.scrollBy({ left: b.dataset.paso * paso, behavior: quieto.matches ? 'auto' : 'smooth' });
  });
  tira.addEventListener('scroll', estado, { passive: true });
  addEventListener('resize', estado);
  flechas.hidden = false;
  estado();
}

// Compartir: menú del dispositivo o, si no lo hay, copiar la dirección
const compartir = document.querySelector('#compartir');
if (compartir && (navigator.share || navigator.clipboard)) {
  const aviso = document.querySelector('#aviso'), url = location.href.split('#')[0];
  compartir.hidden = false;
  compartir.addEventListener('click', async () => {
    try {
      if (navigator.share) return await navigator.share({ title: 'Un patio para jugar. Un barrio con vida.', url });
      await navigator.clipboard.writeText(url);
      aviso.textContent = 'Dirección copiada.';
    } catch (e) {
      if (e.name !== 'AbortError') aviso.textContent = 'No se ha podido compartir. Copia la dirección del navegador.';
    }
  });
}
