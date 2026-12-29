// Sin dependencias y sin rastreo.
(function () {
  var D = JSON.parse(document.getElementById('datos').textContent), $ = function (s) { return Array.from(document.querySelectorAll(s)); };
  var marcas = $('.m'), detalle = document.getElementById('detalle'), base = 'https://fundaciondatapublica.org/mapocho/';
  function nodo(tag, texto, clase) { var n = document.createElement(tag); if (texto) n.textContent = texto; if (clase) n.className = clase; return n; }
  function enlace(texto, url) { var a = nodo('a', texto); a.href = url; a.target = '_blank'; a.rel = 'noopener'; return a; }
  function referencia(id) {
    var d = D[id];
    return d.i + ' (' + d.f + '). ' + d.t + '. ' + d.u + ' — En: Fundación Data Pública, Mapocho: lo que se sabe y lo que falta, ' + id + '. ' + base + '#' + id;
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
  mostrar('B-05');
  $('.ley').forEach(function (b) {
    b.addEventListener('click', function () {
      var ver = b.getAttribute('aria-pressed') === 'false';
      b.setAttribute('aria-pressed', String(ver));
      $('.m.' + b.dataset.k).forEach(function (m) { m.hidden = !ver; });
    });
  });
  var q = document.getElementById('q'), tema = document.getElementById('tema'), cuenta = document.getElementById('cuenta'), filas = $('.fuente');
  var plano = function (t) { return t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); };
  function filtrar() {
    var v = 0, palabras = plano(q.value).split(/\s+/);
    filas.forEach(function (f) {
      var t = plano(f.textContent), ok = (!tema.value || f.dataset.t === tema.value) && palabras.every(function (p) { return t.includes(p); });
      f.hidden = !ok; if (ok) v++;
    });
    cuenta.textContent = v ? v + (v === 1 ? ' fuente' : ' fuentes') : 'No hay fuentes con esa búsqueda. Prueba con otra palabra.';
  }
  q.addEventListener('input', filtrar); tema.addEventListener('change', filtrar);
  function copiar(b, texto) {
    var antes = b.innerHTML;
    navigator.clipboard.writeText(texto).then(function () { b.textContent = 'Copiado'; }, function () { b.textContent = 'No se pudo copiar'; })
      .then(function () { document.getElementById('aviso').textContent = b.textContent; setTimeout(function () { b.innerHTML = antes; document.getElementById('aviso').textContent = ''; }, 2000); });
  }
  $('[data-copiar]').forEach(function (b) { b.addEventListener('click', function () { copiar(b, document.getElementById(b.dataset.copiar).textContent); }); });
  $('[data-cita]').forEach(function (b) { b.addEventListener('click', function () { copiar(b, referencia(b.dataset.cita)); }); });
})();
