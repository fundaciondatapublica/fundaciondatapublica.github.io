// Sin dependencias y sin rastreo.
(function () {
  var D = JSON.parse(document.getElementById('datos').textContent), $ = function (s) { return Array.from(document.querySelectorAll(s)); };
  var marcas = $('.m'), detalle = document.getElementById('detalle');
  function nodo(tag, texto, clase) { var n = document.createElement(tag); if (texto) n.textContent = texto; if (clase) n.className = clase; return n; }
  function enlace(texto, url) { var a = nodo('a', texto); a.href = url; a.target = '_blank'; a.rel = 'noopener'; return a; }
  function mostrar(id) {
    var d = D[id], p = nodo('p');
    marcas.forEach(function (m) { m.setAttribute('aria-pressed', String(m.dataset.id === id)); });
    detalle.textContent = '';
    detalle.append(nodo('p', d.k === 'fa' ? id + ' · No lo encontramos' : id + ' · ' + d.q + ' · ' + d.f, 'meta'), nodo('h3', d.t));
    if (d.k === 'fa') {
      detalle.append(nodo('p', 'Podría tenerlo: ' + d.i + '.'));
      p.append('¿Lo tienes? ', enlace('Escríbenos', 'mailto:fundaciondatapublica@proton.me?subject=' + encodeURIComponent('Los Bronces: tengo un dato, ' + id)));
    } else {
      detalle.append(nodo('p', d.i + (d.n ? '. ' + d.n : '')));
      p.append(enlace('Abrir la fuente (otra pestaña)', d.u));
    }
    detalle.append(p);
  }
  marcas.forEach(function (m) {
    m.setAttribute('aria-pressed', 'false');
    m.title = D[m.dataset.id].i + ': ' + D[m.dataset.id].t;
    m.addEventListener('click', function () { mostrar(m.dataset.id); if (matchMedia('(max-width: 859px)').matches) detalle.scrollIntoView({ block: 'nearest' }); });
  });
  // Cada grupo es una sola parada de tabulación; dentro se avanza con las flechas.
  function flechas(lista) {
    var fijar = function (x) { lista.forEach(function (n) { n.tabIndex = n === x ? 0 : -1; }); };
    lista.forEach(function (n) {
      n.addEventListener('focus', function () { fijar(n); });
      n.addEventListener('keydown', function (ev) {
        var v = lista.filter(function (x) { return !x.hidden; }), i = v.indexOf(n);
        var k = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: v.length - 1 }[ev.key];
        if (k === undefined) return; ev.preventDefault(); if (v[k]) v[k].focus();
      });
    });
    return fijar;
  }
  var grupos = $('.agua').map(function (g) { var l = Array.from(g.querySelectorAll('.m')), f = flechas(l); f(l[0]); return function () { if (!l.some(function (x) { return !x.hidden && x.tabIndex === 0; })) f(l.find(function (x) { return !x.hidden; })); }; });
  $('.ley:not(.lt)').forEach(function (b) {
    b.addEventListener('click', function () {
      var ver = b.getAttribute('aria-pressed') === 'false';
      b.setAttribute('aria-pressed', String(ver));
      $('.m.' + b.dataset.k).forEach(function (m) { m.hidden = !ver; });
      grupos.forEach(function (g) { g(); });
    });
  });
  // Línea de tiempo: un día a la vez, o todo en una lista.
  var dias = $('button.dia'), jornadas = $('.jornada'), caja = document.getElementById('jornadas'), todo = document.getElementById('todo'), actor = document.getElementById('actor'), comuna = document.getElementById('comuna'), institucion = document.getElementById('institucion');
  var diaActual = '2026-12-19', lista = false, nada = nodo('p', 'Ese día no hay hechos con estos filtros.', 'nada');
  caja.append(nada);
  var fijarDia = flechas(dias), avisoDia = document.getElementById('aviso-dia'), volver = document.getElementById('volver'), lineal = matchMedia('(max-width: 999px)');
  function boton() { return dias.find(function (d) { return d.dataset.dia === diaActual; }); }
  function anunciar() { avisoDia.textContent = lista ? 'Lista con todos los días' : boton().getAttribute('aria-label'); }
  function pasa(n) { return $('.lt[data-k="' + n.dataset.k + '"]')[0].getAttribute('aria-pressed') === 'true' && (!actor.value || n.dataset.a === actor.value) && tiene(n.dataset.c, comuna.value) && tiene(n.dataset.o, institucion.value); }
  function tiene(lista, valor) { return !valor || lista.split('; ').includes(valor); }
  function pintar() {
    var hay = 0;
    $('.dia i').forEach(function (i) { i.classList.toggle('fuera', !pasa(i)); });
    dias.forEach(function (d) { d.setAttribute('aria-pressed', String(!lista && d.dataset.dia === diaActual)); });
    jornadas.forEach(function (j) {
      var v = 0;
      j.querySelectorAll('.ev').forEach(function (e) { e.hidden = !pasa(e); if (!e.hidden) v++; });
      j.hidden = !v || (!lista && j.dataset.dia !== diaActual); if (!j.hidden) hay++;
    });
    nada.hidden = hay > 0; nada.textContent = lista ? 'No hay hechos con estos filtros.' : 'Ese día no hay hechos con estos filtros.';
    todo.setAttribute('aria-expanded', String(lista)); todo.textContent = lista ? 'Ver un día a la vez' : 'Ver todo en una lista';
    var k = dias.findIndex(function (d) { return d.dataset.dia === diaActual; });
    fijarDia(dias[k]);
    document.getElementById('ant').setAttribute('aria-disabled', String(lista || k === 0)); document.getElementById('sig').setAttribute('aria-disabled', String(lista || k === dias.length - 1));
  }
  function ir(d) { diaActual = d; lista = false; pintar(); }
  dias.forEach(function (d) { d.addEventListener('click', function () {
    ir(d.dataset.dia);
    if (lineal.matches) { caja.scrollIntoView({ block: 'start' }); var h = $('.jornada:not([hidden]) h3')[0]; if (h) h.focus({ preventScroll: true }); } else anunciar();
  }); });
  [['ant', -1], ['sig', 1]].forEach(function (p) { document.getElementById(p[0]).addEventListener('click', function () {
    if (this.getAttribute('aria-disabled') === 'true') return;
    ir(dias[dias.indexOf(boton()) + p[1]].dataset.dia); anunciar();
  }); });
  todo.addEventListener('click', function () { lista = !lista; pintar(); anunciar(); });
  volver.addEventListener('click', function () { boton().focus({ preventScroll: true }); boton().scrollIntoView({ block: 'center' }); });
  $('.lt').forEach(function (b) { b.addEventListener('click', function () { b.setAttribute('aria-pressed', String(b.getAttribute('aria-pressed') === 'false')); pintar(); }); });
  actor.addEventListener('change', pintar);
  // Al elegir comuna o institución se abre la lista: sus hechos están repartidos en varios días.
  [comuna, institucion].forEach(function (s) { s.addEventListener('change', function () {
    if (s.value) lista = true;
    pintar();
    var v = $('.ev').filter(pasa).length; avisoDia.textContent = v + (v === 1 ? ' hecho' : ' hechos') + ' con estos filtros';
  }); });
  function limpiar(solo) {
    $('.lt').forEach(function (b) { b.setAttribute('aria-pressed', String(!solo || b.dataset.k === solo)); });
    actor.value = comuna.value = institucion.value = '';
  }
  function desdeEnlace() {
    var n = document.getElementById(location.hash.slice(1)); if (!n) return;
    if (n.classList.contains('ev')) { if (!pasa(n)) limpiar(); ir(n.closest('.jornada').dataset.dia); n.scrollIntoView(); }
    var plegado = n.closest('details:not([open])'); if (plegado) { plegado.open = true; n.scrollIntoView(); }
    if (n.classList.contains('fuente')) { completa = true; filtrar(); n.scrollIntoView(); }
  }
  var completa = false, mas = document.getElementById('mas');
  var q = document.getElementById('q'), tema = document.getElementById('tema'), cuenta = document.getElementById('cuenta'), filas = $('.fuente');
  var plano = function (t) { return t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); };
  function filtrar() {
    var v = 0, palabras = plano(q.value).split(/\s+/);
    filas.forEach(function (f) {
      var t = plano(f.textContent), ok = (!tema.value || f.dataset.t === tema.value) && palabras.every(function (p) { return t.includes(p); });
      if (ok) v++; f.hidden = !ok || (!completa && !q.value && !tema.value && v > 6);
    });
    mas.hidden = completa || !!q.value || !!tema.value;
    cuenta.textContent = v ? v + (v === 1 ? ' fuente' : ' fuentes') : 'No hay fuentes con esa búsqueda. Prueba con otra palabra.';
  }
  mas.addEventListener('click', function () { completa = true; filtrar(); });
  q.addEventListener('input', filtrar); tema.addEventListener('change', filtrar);
  function copiar(b, texto) {
    var antes = b.innerHTML;
    navigator.clipboard.writeText(texto).then(function () { b.textContent = 'Copiado'; }, function () { b.textContent = 'No se pudo copiar'; })
      .then(function () { document.getElementById('aviso').textContent = b.textContent; setTimeout(function () { b.innerHTML = antes; document.getElementById('aviso').textContent = ''; }, 2000); });
  }
  $('[data-copiar]').forEach(function (b) { b.addEventListener('click', function () { copiar(b, document.getElementById(b.dataset.copiar).textContent); }); });
  // Línea por etapas: avanza de hito en hito. Solo se mueve sola si la persona lo pide.
  var hist = document.getElementById('historia'), hitos = $('.hito'), repro = document.getElementById('repro'), avisoH = document.getElementById('aviso-hist'), en = -1, reloj = 0;
  var quieto = matchMedia('(prefers-reduced-motion: reduce)');
  var cursor = document.getElementById('cursor'), destacado = document.getElementById('destacado');
  function pintarHito() {
    var h = hitos[en], a = h.querySelector('a'), txt = nodo('div');
    destacado.hidden = false; destacado.textContent = ''; destacado.className = 'destacado ' + h.closest('.etapa').classList[1];
    txt.append(nodo('p', h.dataset.e + ' · ' + h.querySelector('.meta').textContent, 'meta'), nodo('h3', h.querySelector('h4').textContent));
    if (h.dataset.d) txt.append(nodo('p', h.dataset.d));
    if (a) { var b = nodo('a', 'Ver todo lo que pasó ese día'); b.href = a.getAttribute('href'); txt.append(b); }
    destacado.append(h.querySelector('.f').cloneNode(true), txt);
    cursor.value = en; cursor.setAttribute('aria-valuetext', h.querySelector('.f').textContent + ': ' + h.querySelector('h4').textContent);
  }
  function hito(i) {
    en = Math.max(0, Math.min(hitos.length - 1, i)); pintarHito();
    hitos.forEach(function (h, k) { h.classList.toggle('actual', k === en); h.classList.toggle('luego', !!reloj && k > en); });
    var h = hitos[en], modo = quieto.matches ? 'auto' : 'smooth';
    if (matchMedia('(min-width: 860px)').matches) hist.scrollTo({ left: h.offsetLeft - (hist.clientWidth - h.offsetWidth) / 2, behavior: modo });
    else h.scrollIntoView({ block: 'center', behavior: modo });
    if (!reloj) avisoH.textContent = h.querySelector('.f').textContent + ': ' + h.querySelector('h4').textContent;
  }
  function parar() { clearInterval(reloj); reloj = 0; repro.textContent = '▶ Recorrer la historia'; hitos.forEach(function (h) { h.classList.remove('luego'); }); }
  repro.addEventListener('click', function () {
    if (reloj) return parar();
    reloj = setInterval(function () { if (en >= hitos.length - 1) parar(); else hito(en + 1); }, 2600);
    repro.textContent = '❚❚ Detener'; hito(en >= hitos.length - 1 ? 0 : en);
  });
  cursor.addEventListener('input', function () { parar(); hito(+cursor.value); });
  hitos.forEach(function (h, k) { h.addEventListener('click', function (ev) { if (!ev.target.closest('a')) { parar(); hito(k); } }); });
  en = 0; hitos[0].classList.add('actual'); pintarHito();
  document.getElementById('h-ant').addEventListener('click', function () { parar(); hito(en - 1); });
  document.getElementById('h-sig').addEventListener('click', function () { parar(); hito(en + 1); });
  // Esquema de los datos: un ejemplo a la vez; cada recuadro abre su explicación.
  var pieza = '', casoB = $('.caso-b'), casos = $('.caso-esq'), avisoE = document.getElementById('aviso-esq');
  function pintarEsquema() {
    casos.forEach(function (c) {
      c.querySelectorAll('.pieza').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.p === pieza)); });
      // En pantallas chicas la explicación va justo debajo de su recuadro.
      c.querySelectorAll('.panel').forEach(function (p) { p.hidden = p.dataset.p !== pieza; (lineal.matches ? c.querySelector('.p-' + p.dataset.p) : c).append(p); });
    });
    document.getElementById('esq-pista').hidden = !!pieza;
  }
  casoB.forEach(function (b) { b.addEventListener('click', function () {
    casoB.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
    casos.forEach(function (c) { c.hidden = c.dataset.caso !== b.dataset.caso; });
    avisoE.textContent = 'Ejemplo: ' + b.textContent;
  }); });
  $('.pieza').forEach(function (b) { b.addEventListener('click', function () {
    pieza = pieza === b.dataset.p ? '' : b.dataset.p; pintarEsquema();
    if (!pieza) { avisoE.textContent = 'Explicación cerrada'; return; }
    avisoE.textContent = 'Se abrió la explicación: ' + b.querySelector('b').textContent;
    if (lineal.matches) b.scrollIntoView({ block: 'start' });
  }); });
  lineal.addEventListener('change', pintarEsquema); pintarEsquema();
  // Barra de ayuda: cada pregunta lleva a una vista ya preparada.
  var ayuda = $('.guia-ayuda')[0], partes = $('.guia-partes a');
  function cerrar(foco) { if (!ayuda.open) return; ayuda.open = false; if (foco) ayuda.querySelector('summary').focus(); }
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') cerrar(ayuda.contains(document.activeElement)); });
  document.addEventListener('click', function (ev) { if (!ayuda.contains(ev.target)) cerrar(); });
  ayuda.addEventListener('focusout', function (ev) { if (ev.relatedTarget && !ayuda.contains(ev.relatedTarget)) cerrar(); });
  $('.guia-panel a').forEach(function (a) { a.addEventListener('click', function () {
    var v = a.dataset.ver;
    if (v === 'dec' || v === 'comuna') {
      limpiar(v === 'dec' ? 'dec' : ''); lista = v === 'dec'; pintar();
      if (v === 'dec') { var t = $('.ev').filter(pasa).length; avisoDia.textContent = 'Lista con ' + t + ' decisiones del Estado'; }
    }
    if (v === 'q') { q.value = tema.value = ''; filtrar(); }
    cerrar();
    var foco = v === 'comuna' ? comuna : v === 'q' ? q : null;
    if (foco) setTimeout(function () { foco.focus(); }, 0);
  }); });
  var destinos = partes.map(function (a) { return document.querySelector(a.getAttribute('href')); }), espera = 0;
  function marcarParte() {
    espera = 0; var k = -1;
    destinos.forEach(function (d, i) { if (d.getBoundingClientRect().top < innerHeight * .35) k = i; });
    partes.forEach(function (a, i) { if (i === k) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
  }
  addEventListener('scroll', function () { if (!espera) espera = requestAnimationFrame(marcarParte); }, { passive: true });
  marcarParte();
  filtrar(); pintar(); desdeEnlace(); addEventListener('hashchange', desdeEnlace);
})();
