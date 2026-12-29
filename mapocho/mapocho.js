// Sin dependencias y sin rastreo.
(function () {
  var D = JSON.parse(document.getElementById('datos').textContent), $ = function (s) { return Array.from(document.querySelectorAll(s)); };
  var marcas = $('.m'), detalle = document.getElementById('detalle'), base = 'https://fundaciondatapublica.org/mapocho/';
  function nodo(tag, texto, clase) { var n = document.createElement(tag); if (texto) n.textContent = texto; if (clase) n.className = clase; return n; }
  function enlace(texto, url) { var a = nodo('a', texto); a.href = url; a.target = '_blank'; a.rel = 'noopener'; return a; }
  function referencia(id) {
    var d = D[id];
    return d.i + ' (' + d.f + '). ' + d.t + '. ' + d.u + ' — En: Fundación Data Pública, Mapocho: qué pasó y con qué datos se decidió, ' + id + '. ' + base + '#' + id;
  }
  function mostrar(id) {
    var d = D[id], p = nodo('p');
    marcas.forEach(function (m) { m.setAttribute('aria-pressed', String(m.dataset.id === id)); });
    detalle.textContent = '';
    detalle.append(nodo('p', d.k === 'fa' ? id + ' · No lo encontramos' : id + ' · ' + d.q + ' · ' + d.f, 'meta'), nodo('h3', d.t));
    if (d.k === 'fa') {
      detalle.append(nodo('p', 'Podría tenerlo: ' + d.i + '.'));
      p.append('¿Lo tienes? ', enlace('Escríbenos', 'mailto:fundaciondatapublica@proton.me?subject=' + encodeURIComponent('Mapocho: tengo un dato, ' + id)));
    } else {
      detalle.append(nodo('p', d.i + (d.n ? '. ' + d.n : '')));
      p.append(enlace('Abrir la fuente (otra pestaña)', d.u));
    }
    detalle.append(p);
  }
  marcas.forEach(function (m) {
    m.setAttribute('aria-pressed', 'false');
    m.title = D[m.dataset.id].i + ': ' + D[m.dataset.id].t;
    m.addEventListener('click', function () { mostrar(m.dataset.id); detalle.classList.add('elegido'); });
  });
  $('.ley:not(.lt)').forEach(function (b) {
    b.addEventListener('click', function () {
      var ver = b.getAttribute('aria-pressed') === 'false';
      b.setAttribute('aria-pressed', String(ver));
      $('.m.' + b.dataset.k).forEach(function (m) { m.hidden = !ver; });
    });
  });
  // Línea de tiempo: un día a la vez, o todo en una lista.
  var dias = $('button.dia'), jornadas = $('.jornada'), caja = document.getElementById('jornadas'), todo = document.getElementById('todo'), actor = document.getElementById('actor');
  var diaActual = '2026-12-19', lista = false, nada = nodo('p', 'Ese día no hay hechos con estos filtros.', 'nada');
  caja.append(nada);
  function pasa(n) { return $('.lt[data-k="' + n.dataset.k + '"]')[0].getAttribute('aria-pressed') === 'true' && (!actor.value || n.dataset.a === actor.value); }
  function pintar() {
    var hay = 0;
    $('.dia i').forEach(function (i) { i.classList.toggle('fuera', !pasa(i)); });
    dias.forEach(function (d) { d.setAttribute('aria-pressed', String(!lista && d.dataset.dia === diaActual)); });
    jornadas.forEach(function (j) {
      var v = 0;
      j.querySelectorAll('.ev').forEach(function (e) { e.hidden = !pasa(e); if (!e.hidden) v++; });
      j.hidden = !v || (!lista && j.dataset.dia !== diaActual); if (!j.hidden) hay++;
    });
    nada.hidden = hay > 0;
    todo.setAttribute('aria-expanded', String(lista)); todo.textContent = lista ? 'Ver un día a la vez' : 'Ver todo en una lista';
    var k = dias.findIndex(function (d) { return d.dataset.dia === diaActual; });
    document.getElementById('ant').disabled = lista || k === 0; document.getElementById('sig').disabled = lista || k === dias.length - 1;
  }
  function ir(d) { diaActual = d; lista = false; pintar(); }
  dias.forEach(function (d) { d.addEventListener('click', function () {
    ir(d.dataset.dia);
    if (matchMedia('(max-width: 859px)').matches) caja.scrollIntoView({ block: 'start' });
  }); });
  [['ant', -1], ['sig', 1]].forEach(function (p) { document.getElementById(p[0]).addEventListener('click', function () {
    ir(dias[dias.findIndex(function (d) { return d.dataset.dia === diaActual; }) + p[1]].dataset.dia);
  }); });
  todo.addEventListener('click', function () { lista = !lista; pintar(); });
  $('.lt').forEach(function (b) { b.addEventListener('click', function () { b.setAttribute('aria-pressed', String(b.getAttribute('aria-pressed') === 'false')); pintar(); }); });
  actor.addEventListener('change', pintar);
  function desdeEnlace() {
    var n = document.getElementById(location.hash.slice(1)); if (!n) return;
    if (n.classList.contains('ev')) { ir(n.closest('.jornada').dataset.dia); n.scrollIntoView(); }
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
  $('[data-cita]').forEach(function (b) { b.addEventListener('click', function () { copiar(b, referencia(b.dataset.cita)); }); });
  filtrar(); pintar(); desdeEnlace(); addEventListener('hashchange', desdeEnlace);
})();
