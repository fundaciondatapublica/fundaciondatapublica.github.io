#!/usr/bin/env python3
"""Genera mapocho/ desde el catálogo. Uso: python3 _herramientas/mapocho.py RUTA_DEL_REPOSITORIO_LOS_BRONCES"""
import csv, html, json, pathlib, re, sys

R = pathlib.Path(sys.argv[1]); S = pathlib.Path(__file__).resolve().parent.parent
e = lambda t: html.escape(t, quote=True)
tabla = lambda p: list(csv.DictReader((R / p).open(newline="", encoding="utf-8")))
F, B = tabla("catalogo/fuentes.csv"), tabla("catalogo/brechas.csv")
for x in F: x["nota"] = x["nota"].replace(". Índice en expedientes-sma.csv", "")
MES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
SIGLAS = {"SMA": "Superintendencia del Medio Ambiente (SMA)", "DGA": "Dirección General de Aguas (DGA)", "ACHIPIA": "Agencia Chilena para la Inocuidad y Calidad Alimentaria (ACHIPIA)",
          "SEA": "Servicio de Evaluación Ambiental (SEA)", "CDE": "Consejo de Defensa del Estado (CDE)", "SAG": "Servicio Agrícola y Ganadero (SAG)", "Minsal": "Ministerio de Salud (Minsal)",
          "Minsal (DEIS)": "Ministerio de Salud (Minsal), estadísticas DEIS", "Sernageomin": "Servicio Nacional de Geología y Minería (Sernageomin)", "SISS": "Superintendencia de Servicios Sanitarios (SISS)"}
largo = lambda t: " / ".join(SIGLAS.get(y, y) for y in t.split(" / "))
for x in F: x["institucion"] = largo(x["institucion"])
for x in B: x["organismo"] = largo(x["organismo"])
def fecha(f):
    p = f.split("-")
    if len(p) == 3: return f"{int(p[2])} de {MES[int(p[1])-1]} de {p[0]}"
    if len(p) == 2: return f"{MES[int(p[1])-1]} de {p[0]}"
    return f or "sin fecha"
corte = max(x["comprobado"] for x in F if x["comprobado"]); dia = fecha(corte)
URL = "https://fundaciondatapublica.org/mapocho/"
CITA = f"Fundación Data Pública ({corte[:4]}). Mapocho: lo que se sabe y lo que falta [conjunto de datos]. Versión del {dia}. {URL}"
TEMAS = [("Causa", "Qué pasó y quién responde"), ("Agua", "Agua"), ("Salud", "Salud"), ("Ecosistemas", "Ecosistemas"),
         ("Economía y comunidades", "Riego, trabajo y comunidades"), ("Antecedentes", "Antecedentes"), ("Todos", "Todo el caso")]
CL = {"Oficial": "of", "Prensa": "pr", "Empresa": "ot", "Iniciativa independiente": "ot"}
NOM = {"of": "Organismo público", "pr": "Prensa", "ot": "Empresa u otra iniciativa", "fa": "No lo encontramos"}
n = {k: sum(CL[x["tipo"]] == k for x in F) for k in ("of", "pr", "ot")}; n["fa"] = len(B)

datos, filas = {}, []
for t, nombre in TEMAS:
    fs = sorted((x for x in F if x["tema"] == t), key=lambda x: (["of", "ot", "pr"].index(CL[x["tipo"]]), x["fecha"] or "9999"))
    bs = [x for x in B if x["tema"] == t]
    m = []
    for x in fs:
        k = CL[x["tipo"]]; datos[x["id"]] = dict(k=k, t=x["titulo"], i=x["institucion"], f=fecha(x["fecha"]), n=x["nota"], u=x["enlace"], q=x["tipo"])
        m.append(f'<button type="button" class="m {k}" data-id="{x["id"]}" aria-label="{e(NOM[k])}: {e(x["institucion"])}, {e(x["titulo"])}"><i></i></button>')
    for x in bs:
        datos[x["id"]] = dict(k="fa", t=x["que_falta"], i=x["organismo"])
        m.append(f'<button type="button" class="m fa" data-id="{x["id"]}" aria-label="Falta: {e(x["que_falta"])}"><i></i></button>')
    cuenta = f"{len(fs)} {'fuente' if len(fs) == 1 else 'fuentes'}" + (f", {len(bs)} {'falta' if len(bs) == 1 else 'faltan'}" if bs else "")
    filas.append(f'<div class="cauce" role="group" aria-label="{e(nombre)}: {cuenta}"><h3>{e(nombre)}<small>{cuenta}</small></h3><div class="agua">{"".join(m)}</div></div>')

lista = "\n".join(
    f'<li id="{x["id"]}" class="fuente" data-k="{CL[x["tipo"]]}" data-t="{e(x["tema"])}"><p class="meta">{x["id"]} · {e(dict(TEMAS)[x["tema"]])} · {e(x["tipo"])}</p>'
    f'<h3><a href="{e(x["enlace"])}" target="_blank" rel="noopener">{e(x["titulo"])}<span class="skip"> (se abre en otra pestaña)</span></a></h3><p>{e(x["institucion"])}, {fecha(x["fecha"])}.{" " + e(x["nota"]).rstrip(".") + "." if x["nota"] else ""}'
    f'{" <b>El enlace no respondía al " + dia + ".</b>" if "404" in x["estado_enlace"] else ""}</p><button type="button" class="copiar" data-cita="{x["id"]}">Copiar referencia<span class="skip"> de {x["id"]}</span></button></li>' for x in F)
faltan = "\n".join(f'<li id="{x["id"]}"><b>{e(x["que_falta"])}</b><span>Podría tenerlo: {e(x["organismo"])}</span></li>' for x in B)
opciones = "".join(f'<option value="{e(t)}">{e(nm)}</option>' for t, nm in TEMAS)
leyenda = "".join(f'<button type="button" class="ley" data-k="{k}" aria-pressed="true"><i class="{k}"></i>{NOM[k]} <b>{n[k]}</b></button>' for k in ("of", "pr", "ot", "fa"))

inicio = (S / "index.html").read_text(encoding="utf-8")
def parte(a, b):
    t = inicio[inicio.index(a):inicio.index(b) + len(b)]
    t = re.sub(r'href="#(top)?', lambda m: 'href="/' if m[1] else 'href="/#', t)
    return re.sub(r'(href|src)="(assets/|privacidad)', r'\1="/\2', t)
nav, pie = parte('<nav class="nav"', "</nav>"), parte('<footer class="pie">', "</footer>")
css = re.search(r"assets/site\.css\?v=\d+", inicio)[0]
desc = f"{len(F)} fuentes sobre los vertimientos al río Mapocho y {len(B)} datos que todavía no encontramos. Para consultar, citar y reutilizar."
ld = {"@context": "https://schema.org", "@type": "Dataset", "name": "Mapocho: lo que se sabe y lo que falta", "description": desc, "url": URL,
      "inLanguage": "es-CL", "dateModified": corte, "license": "https://creativecommons.org/licenses/by-sa/4.0/deed.es", "isAccessibleForFree": True,
      "creator": {"@id": "https://fundaciondatapublica.org/#organizacion", "@type": "Organization", "name": "Fundación Data Pública", "url": "https://fundaciondatapublica.org/"},
      "keywords": ["río Mapocho", "Los Bronces", "calidad del agua", "transparencia", "datos abiertos"], "spatialCoverage": "Cuenca del río Mapocho, Región Metropolitana, Chile",
      "citation": CITA, "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": URL + a} for a in ("fuentes.csv", "faltan.csv")]}
insertar = f'<iframe src="{URL}?insertar" title="Mapocho: lo que se sabe y lo que falta. Fundación Data Pública" width="100%" height="1000" style="border:0" loading="lazy"></iframe>'
bib = f"@misc{{datapublica_mapocho_{corte[:4]},\n  author = {{{{Fundación Data Pública}}}},\n  title  = {{Mapocho: lo que se sabe y lo que falta}},\n  year   = {{{corte[:4]}}},\n  note   = {{Conjunto de datos, versión del {dia}}},\n  url    = {{{URL}}}\n}}"

import math
def rio():
    # Siete cauces, uno por tema, que se juntan en un río. Adorno: el tramo punteado recuerda lo que falta.
    t = []
    for k in range(7):
        y0, y1 = 20 + k * 78, 250 + (k - 3) * 15
        pts = []
        for i in range(61):
            u = i / 60; w = u * u * (3 - 2 * u)
            pts.append((round(700 * u, 1), round(y0 + (y1 - y0) * w + math.sin(u * 9 + k * .9) * 13 * (1 - .55 * w), 1)))
        d = lambda q: "M" + " L".join(f"{a} {b}" for a, b in q)
        corte_ = 36 + (k * 5) % 13
        col = ["#A9CFD8", "#7FB6C4", "#C9B8F0"][k % 3]
        t.append(f'<path d="{d(pts[:corte_])}" stroke="{col}" stroke-width="11"/><path d="{d(pts[corte_:])}" stroke="#8A4A00" stroke-width="2.5" stroke-dasharray="1 9"/>')
    return '<svg class="rio" viewBox="0 0 700 520" aria-hidden="true" fill="none" stroke-linecap="round" stroke-linejoin="round">' + "".join(t) + "</svg>"
rio = rio()

pagina = f'''<!DOCTYPE html>
<html lang="es-CL">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mapocho: lo que se sabe y lo que falta · Data Pública</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Fundación Data Pública">
<meta property="og:locale" content="es_CL">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="Mapocho: lo que se sabe y lo que falta">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{URL}compartir.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Mapocho: lo que se sabe y lo que falta. {len(F)} fuentes y {len(B)} datos que no encontramos.">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#4C1D95">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/{css}">
<link rel="stylesheet" href="mapocho.css?v={corte.replace("-", "")}">
<script>if (location.search.indexOf("insertar") > -1) document.documentElement.className = "insertado";</script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#contenido">Saltar al contenido</a>
{nav}
<main id="contenido">
<header class="mp-hero">{rio}<div class="wrap">
<p class="kicker">Los Bronces y el río Mapocho · revisado el {dia}</p>
<h1>Mapocho: <span>lo que se sabe</span> <span>y lo que falta</span></h1>
<p class="bajada">Reunimos <b>{len(F)} fuentes</b> sobre los vertimientos de la mina Los Bronces y sus consecuencias. También anotamos <b class="mp-falta-n">{len(B)} datos que no encontramos</b>. Puedes revisarlo, citarlo y usarlo.</p>
</div></header>

<section class="mp-viz" aria-labelledby="t-viz"><div class="wrap">
<h2 id="t-viz">Cada marca es una fuente. Las vacías son lo que falta.</h2>
<div class="leyenda" role="group" aria-label="Mostrar u ocultar tipos">{leyenda}</div>
<p class="mp-salto"><a href="#fuentes">Ir a la lista completa</a></p>
<div class="cauces">{"".join(filas)}</div>
<div class="detalle" id="detalle" aria-live="polite"><p>Elige una marca para ver de qué se trata.</p></div>
<p class="solo-insertado">Fuente: <a href="{URL}" target="_blank" rel="noopener">Fundación Data Pública, fundaciondatapublica.org/mapocho</a> · {dia} · CC BY-SA 4.0</p>
</div></section>

<section class="mp-caso" aria-labelledby="t-caso"><div class="wrap dos">
<div><p class="kicker">Por qué importa</p><h2 id="t-caso">Dos organismos, dos varas</h2>
<p>El 26 de diciembre se autorizó volver a regar con agua del Mapocho. La autoridad explicó que el cobre y el manganeso no superaban lo que el río ha registrado históricamente.</p>
<p>La agencia de inocuidad alimentaria, ACHIPIA, comparó con otra referencia: la norma de riego. En la muestra del 25 de diciembre, horas antes de abrir las compuertas, ambos metales la superaban.</p>
<p><b>Las dos cosas pueden ser ciertas. ¿Por qué se usó una referencia y no la otra?</b></p>
<p class="nota">Superar la norma de riego no equivale a un riesgo para la salud, según la misma ACHIPIA. El cadmio estaba en 10 % de su límite. Fuentes: <a href="https://dga.mop.gob.cl/dga-deja-sin-efecto-orden-de-cierre-de-bocatomas-del-rio-san-francisco-y-de-cauces-canales-o-sistemas-que-reciben-sus-aportes/" target="_blank" rel="noopener">DGA</a> y <a href="https://www.achipia.gob.cl/wp-content/uploads/2026/12/Minuta-Tecnica-N%C2%B015_-seguimiento-de-los-riesgos-agronomicos-y-de-inocuidad-evento-Los-Bronces.pdf" target="_blank" rel="noopener">ACHIPIA, minuta 15 (PDF)</a>.</p></div>
<figure class="barras"><figcaption><b>Metales en la bocatoma Las Mercedes</b><br>25 de diciembre, 05:40, en miligramos por litro</figcaption>
<div class="b"><span>Manganeso</span><div class="pista"><i style="width:78%"></i><u></u></div><b>0,31</b></div>
<div class="b"><span>Cobre</span><div class="pista"><i style="width:72.5%"></i><u></u></div><b>0,29</b></div>
<p class="norma">La línea marca la norma de riego: 0,20 para ambos.</p></figure>
</div></section>

<section class="mp-falta" aria-labelledby="t-falta"><div class="wrap">
<h2 id="t-falta">Lo que no encontramos</h2>
<p class="intro">Puede existir y no estar a la vista. Si tienes alguno de estos datos, o sabes dónde está, <a href="mailto:fundaciondatapublica@proton.me?subject=Mapocho%3A%20tengo%20un%20dato">escríbenos</a>.</p>
<ul class="faltan">{faltan}</ul>
</div></section>

<section class="mp-lista" id="fuentes" aria-labelledby="t-lista"><div class="wrap">
<h2 id="t-lista">Todas las fuentes</h2>
<div class="buscador"><label>Buscar<input id="q" type="search" placeholder="Por ejemplo: manganeso, SMA, riego"></label><label>Tema<select id="tema"><option value="">Todos los temas</option>{opciones}</select></label></div>
<p id="cuenta" role="status">{len(F)} fuentes</p>
<ul class="fuentes">{lista}</ul>
</div></section>

<section class="mp-usar" id="usar" aria-labelledby="t-usar"><div class="wrap">
<h2 id="t-usar">Úsalo y cítanos</h2>
<p class="intro">Prensa, clases, tesis, oficios, causas o redes: puedes usarlo sin pedir permiso. Solo menciona a la Fundación Data Pública y comparte con la <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.es" target="_blank" rel="noopener">misma licencia, CC BY-SA 4.0</a>. Los documentos enlazados conservan la suya.</p>
<div class="usos">
<div><h3>Citar</h3><pre id="c-cita" tabindex="0">{e(CITA)}</pre><button type="button" class="btn btn-chico" data-copiar="c-cita">Copiar cita</button></div>
<div><h3>Insertar en tu sitio</h3><pre id="c-ins" tabindex="0">{e(insertar)}</pre><button type="button" class="btn btn-chico" data-copiar="c-ins">Copiar código</button></div>
<div><h3>Descargar</h3><ul><li><a href="fuentes.csv" download>Fuentes, en CSV</a></li><li><a href="faltan.csv" download>Lo que falta, en CSV</a></li><li><a href="https://github.com/fundaciondatapublica/los-bronces" target="_blank" rel="noopener">Repositorio en GitHub</a></li></ul></div>
<div><h3>BibTeX</h3><pre id="c-bib" tabindex="0">{e(bib)}</pre><button type="button" class="btn btn-chico" data-copiar="c-bib">Copiar BibTeX</button></div>
</div>
<p class="nota">¿Encontraste un error o falta una fuente? <a href="mailto:fundaciondatapublica@proton.me?subject=Mapocho%3A%20correcci%C3%B3n">Avísanos</a> y lo corregimos.</p>
</div></section>
</main>
{pie}
<div class="skip" id="aviso" role="status"></div>
<script type="application/json" id="datos">{json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")}</script>
<script src="mapocho.js?v={corte.replace("-", "")}"></script>
</body>
</html>
'''
(S / "mapocho/index.html").write_text(pagina, encoding="utf-8")
for a, b in (("fuentes", "fuentes"), ("faltan", "brechas")):
    (S / f"mapocho/{a}.csv").write_bytes(b"\xef\xbb\xbf" + (R / f"catalogo/{b}.csv").read_bytes())
print(len(F), "fuentes,", len(B), "faltantes;", n)
