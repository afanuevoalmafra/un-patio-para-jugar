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

// Animaciones: se cargan al acercarse, se paran al alejarse y siempre se pueden pausar.
// Si el dispositivo pide menos movimiento, se queda la imagen fija y solo se mueven si se pulsa el botón.
{
  const calma = matchMedia('(prefers-reduced-motion: reduce)');
  const ICONOS = { pausar: 'M5 3h5v18H5zM14 3h5v18h-5z', reproducir: 'M6 3l15 9-15 9z' };
  const vigia = new IntersectionObserver(vistas => {
    for (const { target, isIntersecting } of vistas) target.cerca(isIntersecting);
  }, { rootMargin: '150px 0px', threshold: .01 });
  for (const caja of document.querySelectorAll('.anima')) {
    const { video, vertical } = caja.dataset, v = document.createElement('video'), b = document.createElement('button');
    let quiere = !calma.matches;
    Object.assign(v, { muted: true, loop: true, playsInline: true, preload: 'none', tabIndex: -1 });
    v.setAttribute('aria-hidden', 'true');
    v.hidden = true;
    b.type = 'button';
    const pintar = () => {
      const accion = v.paused ? 'reproducir' : 'pausar';
      b.setAttribute('aria-label', v.paused ? 'Reproducir la animación' : 'Pausar la animación');
      b.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${ICONOS[accion]}"/></svg>`;
    };
    const mover = () => {
      if (!v.src) v.src = (vertical && matchMedia('(max-width: 700px)').matches ? vertical : video) + '.mp4';
      v.play().catch(() => {});
    };
    v.addEventListener('playing', () => { v.hidden = false; });
    for (const e of ['play', 'pause']) v.addEventListener(e, pintar);
    b.addEventListener('click', () => {
      quiere = v.paused;
      if (quiere) mover(); else v.pause();
    });
    calma.addEventListener('change', () => {
      quiere = !calma.matches;
      if (!quiere) v.pause();
    });
    caja.cerca = si => {
      if (si && quiere) mover(); else v.pause();
    };
    pintar();
    caja.append(v, b);
    vigia.observe(caja);
  }
}

// Correo: va codificado para que no lo recojan los robots; el enlace se monta al pulsar el botón
for (const caja of document.querySelectorAll('.correo')) {
  const boton = caja.querySelector('button');
  boton.hidden = false;
  boton.addEventListener('click', () => {
    const correo = [caja.dataset.u, caja.dataset.d].map(atob).join(String.fromCharCode(64));
    const a = document.createElement('a');
    a.href = 'mailto:' + correo;
    a.textContent = correo;
    boton.replaceWith(a);
    a.focus();
    if (!navigator.clipboard) return;
    const copiar = document.createElement('button');
    copiar.type = 'button';
    copiar.className = 'boton';
    copiar.textContent = 'Copiar';
    copiar.setAttribute('aria-label', 'Copiar el correo');
    const estado = document.createElement('span');
    estado.setAttribute('role', 'status');
    copiar.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(correo);
        estado.textContent = 'Copiado.';
      } catch {
        estado.textContent = 'No se ha podido copiar.';
      }
    });
    caja.append(copiar, estado);
  });
}

// Volver arriba: aparece al bajar una pantalla, se queda por encima del pie y se aparta de los controles
{
  const boton = document.querySelector('.arriba'), pie = document.querySelector('footer');
  const calma = matchMedia('(prefers-reduced-motion: reduce)');
  let pendiente = false;
  const colocar = () => {
    pendiente = false;
    const sube = Math.max(0, document.documentElement.clientHeight - pie.getBoundingClientRect().top);
    boton.style.transform = sube ? `translateY(${-sube}px)` : '';
    const b = boton.getBoundingClientRect(), aire = 8;
    const tapa = [...document.querySelectorAll('.anima button, #video video, .flechas button, .boton')].some(e => {
      const r = e.getBoundingClientRect();
      return r.width && r.left < b.right + aire && r.right > b.left - aire && r.top < b.bottom + aire && r.bottom > b.top - aire;
    });
    boton.classList.toggle('visible', scrollY > innerHeight * .9 && !tapa);
  };
  const avisar = () => {
    if (!pendiente) {
      pendiente = true;
      requestAnimationFrame(colocar);
    }
  };
  addEventListener('scroll', avisar, { passive: true });
  addEventListener('resize', avisar);
  boton.addEventListener('click', () => {
    document.querySelector('#inicio').focus({ preventScroll: true });
    scrollTo({ top: 0, behavior: calma.matches ? 'auto' : 'smooth' });
  });
  colocar();
}
