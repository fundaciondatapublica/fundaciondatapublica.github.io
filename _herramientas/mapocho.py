#!/usr/bin/env python3
"""Genera mapocho/ desde el catálogo. Uso: python3 _herramientas/mapocho.py RUTA_DEL_REPOSITORIO_LOS_BRONCES"""
import csv, html, json, pathlib, re, sys

R = pathlib.Path(sys.argv[1]); S = pathlib.Path(__file__).resolve().parent.parent
e = lambda t: html.escape(t, quote=True)
tabla = lambda p: list(csv.DictReader((R / p).open(newline="", encoding="utf-8")))
F, B = tabla("catalogo/fuentes.csv"), [x for x in tabla("catalogo/brechas.csv") if x["estado"] != "Encontrada"]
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
corte = max([x["comprobado"] for x in F if x["comprobado"]] + [json.loads((R / "publicacion.json").read_text(encoding="utf-8"))["fecha"]]); dia = fecha(corte)
URL = "https://fundaciondatapublica.org/mapocho/"
PUB = json.loads((R / "publicacion.json").read_text(encoding="utf-8"))
AUT = PUB["autores"]; NOMBRE = PUB["titulo"].split(". ")[0]
CITA = "Fundación Data Pública [" + "; ".join(f"{a['apellido']}, {a['nombre']}" for a in AUT) + f"] ({corte[:4]}). {PUB['titulo']} (versión {PUB['version']}) [conjunto de datos]. " + (f"https://doi.org/{PUB['doi']}" if PUB["doi"] else URL)
TEMAS = [("Causa", "Qué pasó y quién responde"), ("Agua", "Agua"), ("Salud", "Salud"), ("Ecosistemas", "Ecosistemas"),
         ("Economía y comunidades", "Riego, trabajo y comunidades"), ("Antecedentes", "Antecedentes"), ("Todos", "Todo el caso")]
CL = {"Oficial": "of", "Prensa": "pr", "Empresa": "ot", "Iniciativa independiente": "ot", "Estudio encargado": "ot"}
NOM = {"of": "Organismo público", "pr": "Prensa", "ot": "Empresa, estudio u otra iniciativa", "fa": "No lo encontramos"}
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
    f'{" <b>El enlace no respondía al " + dia + ".</b>" if "404" in x["estado_enlace"] else ""}</p></li>' for x in F)
URLF = {x["id"]: x["enlace"] for x in F}
def con_fuentes(t):  # convierte «LB-063» en un enlace a esa fuente
    return re.sub(r"LB-\d{3}", lambda m: f'<a href="{e(URLF[m[0]])}" target="_blank" rel="noopener">{m[0]}<span class="skip"> (se abre en otra pestaña)</span></a>', e(t))
PRIMERO = ["B-05", "B-15", "B-12", "B-03", "B-16", "B-09"]
B.sort(key=lambda x: PRIMERO.index(x["id"]) if x["id"] in PRIMERO else 99)
faltan = "\n".join(f'<li id="{x["id"]}"><b>{con_fuentes(x["que_falta"])}</b><span>Podría tenerlo: {e(x["organismo"])}</span><a class="tengo" href="mailto:fundaciondatapublica@proton.me?subject=Mapocho%3A%20tengo%20un%20dato%20que%20falta%20({x["id"]})">Lo tengo o sé dónde está<span class="skip"> ({x["id"]}, abre tu correo)</span></a></li>' for x in B)
opciones = "".join(f'<option value="{e(t)}">{e(nm)}</option>' for t, nm in TEMAS)
leyenda = "".join(f'<button type="button" class="ley" data-k="{k}" aria-pressed="true"><i class="{k}"></i>{NOM[k]} <b>{n[k]}</b></button>' for k in ("of", "pr", "ot", "fa"))

from datetime import date, timedelta
LT = tabla("linea-de-tiempo/linea.csv")
TIPOS = [("Río", "cau", "En el río"), ("Decisión", "dec", "Decisiones del Estado"), ("Justicia y política", "jus", "Justicia y política"), ("Pedido de datos", "ped", "Pedidos de datos"), ("Dicho", "dic", "Dichos de autoridades")]
CT = {a: b for a, b, _ in TIPOS}
NL = "\n"; nped = sum(x["tipo"] == "Pedido de datos" for x in LT); sinr = sum(x["tipo"] == "Pedido de datos" and x["datos_o_respuesta"] == "No encontramos respuesta" for x in LT)
OT = '<span class="skip"> (se abre en otra pestaña)</span>'
TR = {x["id"]: x for x in tabla("tramites/tramites.csv")}
DS = "lunes martes miércoles jueves viernes sábado domingo".split()
def evento(x):
    k = CT[x["tipo"]]; ext = ""
    if k == "dec": ext = f'<p class="dato"><b>¿Están los datos o documentos?</b> {con_fuentes(x["datos_o_respuesta"])}.</p>'
    elif k == "ped": ext = f'<p class="dato"><b>¿Hubo respuesta?</b> {e(x["datos_o_respuesta"])}.</p>'
    fuente = "Fuente: " + x["respaldo"].lower() + (", " + x["datos_o_respuesta"] if k == "dic" else "")
    dia = lambda f: f"{int(f[8:])} de {MES[int(f[5:7])-1]}" + ("" if f[:4] == "2026" else f" de {f[:4]}")
    hecho = "día sin confirmar" if x["fecha_de_la_nota"] == "Sí" else dia(x["fecha"]) + (", según la prensa" if x["respaldo"] == "Prensa" else "")
    fechas = (f'<b>En prensa:</b> {dia(x["fecha_prensa"])} · ' if x.get("fecha_prensa") else "") + f"<b>Hecho o documento:</b> {hecho}"
    det = x["detalle"]
    return (f'<li class="ev {k}" id="{x["id"]}" data-k="{k}" data-a="{e(x["actor"])}" data-c="{e(x["comuna"])}" data-o="{e(x["institucion"])}"><p class="meta"><i class="{k}"></i>{e(x["tipo"])} · {e(x["institucion"].replace("; ", ", "))}</p><h4>{e(x["titulo"])}</h4>'
            + (f'<p{" class=cita-t" if k == "dic" else ""}>{e(det)}</p>' if det else "") + ext
            + (f'<p class="dato"><b>{"Comunas" if ";" in x["comuna"] else "Comuna"}:</b> {e(x["comuna"].replace("; ", ", "))}</p>' if x["comuna"] else "")
            + f'<p class="dato">{fechas}</p>'
            + "".join(f'<p class="dato"><b>Trámite:</b> <a href="{e(TR[t]["enlace"])}" target="_blank" rel="noopener">{e(TR[t]["tramite"])}{OT}</a>. Estado: {e(TR[t]["estado"][0].lower() + TR[t]["estado"][1:])}.</p>' for t in x["tramite"].split("; ") if t)
            + (f'<p class="dato"><b>En el catálogo:</b> {con_fuentes(x["fuente"].replace("; ", ", "))}</p>' if x["fuente"] else "")
            + f'<p class="pie-ev"><a href="{e(x["enlace"])}" target="_blank" rel="noopener">{e(fuente)}<span class="skip"> (se abre en otra pestaña)</span></a></p></li>')
dias, ini, fin = [], date(2026, 11, 25), date.fromisoformat(max(x["fecha"] for x in LT))
grupos = [("antes", "Antes", "Antes del 25 de noviembre", [x for x in LT if x["fecha"] < str(ini)])]
z = ini
while z <= fin:
    grupos.append((str(z), f"{z.day}", f"{DS[z.weekday()]} {z.day} de {MES[z.month-1]}", [x for x in LT if x["fecha"] == str(z)])); z += timedelta(1)
col, det = [], []
for key, corto, texto, xs in grupos:
    mes = "" if key == "antes" else (f'<em>{MES[int(key[5:7])-1][:3]}</em>' if key[8:] in ("01",) or key == str(ini) else "")
    ms = "".join(f'<i class="{CT[x["tipo"]]}" data-k="{CT[x["tipo"]]}" data-a="{e(x["actor"])}" data-c="{e(x["comuna"])}" data-o="{e(x["institucion"])}"></i>' for x in xs)
    if xs:
        col.append(f'<button type="button" class="dia" data-dia="{key}" aria-pressed="false" aria-label="{e(texto)}: {len(xs)} {"hecho" if len(xs) == 1 else "hechos"}"><span class="pila">{ms}</span><span class="num">{corto}{mes}</span></button>')
        fch = "".join(f"<br><small>{x['id']}: {fecha(x['fecha'])}</small>" for x in xs) if key == "antes" else ""
        det.append(f'<section class="jornada" data-dia="{key}"><h3 tabindex="-1">{e(texto[0].upper() + texto[1:])}{fch}</h3><ul>{"".join(evento(x) for x in xs)}</ul></section>')
    else:
        col.append(f'<span class="dia vacio"><span class="num">{corto}{mes}</span></span>')
cont = {k: sum(CT[x["tipo"]] == k for x in LT) for k in CT.values()}
ley_t = "".join(f'<button type="button" class="ley lt" data-k="{k}" aria-pressed="true"><i class="{k}"></i>{nm} <b>{cont[k]}</b></button>' for _, k, nm in TIPOS)
actores = "".join(f'<option>{e(a)}</option>' for a in sorted({x["actor"] for x in LT}))
def opciones_de(c):
    v = [p for x in LT for p in x[c].split("; ") if p]
    return "".join(f'<option value="{e(a)}">{e(a)} ({v.count(a)})</option>' for a in sorted(set(v), key=lambda t: t.translate(str.maketrans("ÁÉÍÓÚáéíóú", "AEIOUaeiou"))))
sin = sum(x["tipo"] == "Decisión" and x["datos_o_respuesta"].startswith("No encontramos") for x in LT)
par = sum(x["tipo"] == "Decisión" and x["datos_o_respuesta"].startswith("En parte") for x in LT)
ndec, nped = cont["dec"], cont["ped"]
MN = tabla("datos/manganeso-los-almendros.csv")
import statistics
antes = [float(x["valor_mg_l"] or x["limite_cuantificacion_mg_l"] or 0) for x in MN if x["fecha"] < "2026-11-25"]
nuevas = [(x["fecha"], float(x["valor_mg_l"])) for x in MN if x["fecha"] >= "2026-11-25" and x["valor_mg_l"]]
DGA = tabla("datos/manganeso-informes-dga.csv"); dv = lambda x: float((x["manganeso_total_mg_l"] or "0").lstrip("<"))
dmax = max(DGA, key=dv); dult = [x for x in DGA if "ALMENDROS" in x["punto"].upper() and x["manganeso_total_mg_l"]][-1]
sobre = sum(v > .2 for v in antes); a0, a1 = MN[0]["fecha"][:4], max(x["fecha"] for x in MN if x["fecha"] < "2026-11-25")[:4]
num = lambda v: (f"{v:.1f}" if v >= 1 else f"{v:.2f}").replace(".", ",")
tope = max(v for _, v in nuevas) * 1.02
barra = lambda t, v, c="": f'<div class="b {c}"><span>{t}</span><div class="pista"><i style="width:{max(v / tope * 100, .6):.1f}%"></i></div><b>{num(v)}</b></div>'
mn_ref = barra("Valor habitual", statistics.median(antes), "ref") + barra("Máximo anterior", max(antes), "ref")
mn_nue = "".join(barra(f"{int(f[8:])} de {MES[int(f[5:7])-1]}", v) for f, v in nuevas)
peor = max(nuevas, key=lambda x: x[1])[0]; dpeor = f"{int(peor[8:])} de {MES[int(peor[5:7])-1]}"
veces = round(max(v for _, v in nuevas) / max(antes))

inicio = (S / "index.html").read_text(encoding="utf-8")
def parte(a, b):
    t = inicio[inicio.index(a):inicio.index(b) + len(b)]
    t = re.sub(r'href="#(top)?', lambda m: 'href="/' if m[1] else 'href="/#', t)
    return re.sub(r'(href|src)="(assets/|privacidad)', r'\1="/\2', t)
nav, pie = parte('<nav class="nav"', "</nav>"), parte('<footer class="pie">', "</footer>")
css = re.search(r"assets/site\.css\?v=\d+", inicio)[0]
desc = f"Línea de tiempo con {len(LT)} hechos sobre los vertimientos de la mina Los Bronces, de Anglo American Sur, al río Mapocho y {len(F)} fuentes para consultar, citar y reutilizar."
ld = {"@context": "https://schema.org", "@type": "Dataset", "name": NOMBRE, "description": desc, "url": URL,
      "alternateName": ["Cuenten la dura", "Contaminación del río Mapocho"], "isPartOf": {"@id": "https://fundaciondatapublica.org/#sitio"}, "inLanguage": "es-CL", "dateModified": corte, "license": "https://creativecommons.org/licenses/by-sa/4.0/deed.es", "isAccessibleForFree": True,
      "version": PUB["version"], "author": [{"@id": "https://fundaciondatapublica.org/#organizacion", "@type": "Organization", "name": "Fundación Data Pública"}] + [dict({"@type": "Person", "familyName": a["apellido"], "givenName": a["nombre"]}, **({"@id": "https://orcid.org/" + a["orcid"]} if a["orcid"] else {})) for a in AUT],
      **({"identifier": "https://doi.org/" + PUB["doi"]} if PUB["doi"] else {}), "publisher": {"@id": "https://fundaciondatapublica.org/#organizacion", "@type": "Organization", "name": "Fundación Data Pública", "url": "https://fundaciondatapublica.org/"},
      "keywords": ["río Mapocho", "Los Bronces", "Anglo American", "calidad del agua", "transparencia", "datos abiertos"], "spatialCoverage": "Cuenca del río Mapocho, Región Metropolitana, Chile",
      "citation": CITA, "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": URL + a} for a in ("linea.csv", "fuentes.csv", "tramites.csv", "obligaciones.csv", "faltan.csv", "manganeso.csv", "manganeso-dga.csv")]}
insertar = f'<iframe src="{URL}?insertar" title="{NOMBRE}. Fundación Data Pública" width="100%" height="1000" style="border:0" loading="lazy"></iframe>'
bib = f"@misc{{datapublica_losbronces_{corte[:4]},\n  author = {{{{{{Fundación Data Pública}}}} and {' and '.join(a['apellido'] + ', ' + a['nombre'] for a in AUT)}}},\n  publisher = {{{{Fundación Data Pública}}}},\n  title  = {{{NOMBRE}}},\n  year   = {{{corte[:4]}}},\n  note   = {{Conjunto de datos, versión {PUB['version']}, {fecha(PUB['fecha'])}}},\n  url    = {{{URL}}}\n}}"

def fte(i, quien): return f'<a href="{e(next(x["enlace"] for x in LT if x["id"] == i))}" target="_blank" rel="noopener">{quien}<span class="skip"> (se abre en otra pestaña)</span></a>'
import math, hashlib
huella = lambda f: hashlib.sha1((S / "mapocho" / f).read_bytes()).hexdigest()[:8]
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

# Sección opcional: con un segundo argumento se genera solo una vista previa local, sin tocar la página publicada.
extra = pathlib.Path(sys.argv[2]).read_text(encoding="utf-8") if len(sys.argv) > 2 else ""

# Línea de tiempo por etapas: los hitos se eligen aquí; título, fecha y tipo salen de la tabla.
ETAPAS = [("Así empezó", ["L-003", "L-005", "L-007"]), ("Primeras medidas y cargos", ["L-008", "L-015", "L-027"]), ("El 19 de diciembre", ["L-034", "L-036", "L-037"]),
          ("Llega a la justicia y al Congreso", ["L-058", "L-064", "L-065", "L-068", "L-069"]), ("Cómo sigue", ["L-077", "L-081"])]
PROX = [("2027-01-15", "Termina la paralización, salvo que se renueve"), ("2027-01-20", "Vence el plazo de la empresa para responder a los cargos")]
XL = {x["id"]: x for x in LT}
def dia_mes(f): return f'<b class="f"><span>{int(f[8:])}</span> {MES[int(f[5:7])-1][:3]}</b>'
COL, ALTO, ANCHO_RIO = 142, 104, 52
cota = lambda x: ALTO / 2 + 18 * math.sin(x / 230 + .6)   # el curso del río
COLORES = ["#0E6E86", "#6D28D9", "#8A4A00", "#1E1B14", "#4C1D95"]
def cauce_(x0, x1, dy=0): return "M" + " L".join(f"{x:.0f} {cota(x) + dy:.1f}" for x in [x0 + (x1 - x0) * i / 40 for i in range(41)])
def dibujo(tramos, n):
    # tramos: (etapa, primera columna, hitos pasados, hitos futuros)
    s, w = "", COL * n + 40
    for k, c, pas, fut in tramos:
        a = COL * (c - 1); b = a + COL * pas; fin = b + COL * fut + 40
        s += f'<path d="{cauce_(a - (1 if k else 0), b + (24 if fut else 0))}" stroke="{COLORES[k]}" stroke-width="{ANCHO_RIO}"/>'
        if fut: s += "".join(f'<path d="{cauce_(b + 24, fin, d)}" stroke="{COLORES[k]}" stroke-width="3" stroke-dasharray="9 8"/>' for d in (-24, 24))
        s += f'<path id="rio-{k}" d="{cauce_(a + 24, b + COL * fut, 6)}" stroke="none"/><text fill="#fff" font-size="18" font-weight="800"><textPath href="#rio-{k}">{e(ETAPAS[k][0])}</textPath></text>'
        for i in range(pas + fut):
            x = COL * (c - 1 + i) + 1.5; arr = (c + i) % 2
            y = cota(x) + (-1 if arr else 1) * ANCHO_RIO / 2
            s += f'<path d="M{x} {0 if arr else ALTO} V{y:.1f}" stroke="{COLORES[k]}" stroke-width="3"/><circle cx="{x + (8 if x < 9 else 0)}" cy="{y:.1f}" r="8" fill="#F6F3EC" stroke="{COLORES[k]}" stroke-width="4"/>'
    return f'<svg class="curso" viewBox="0 0 {w} {ALTO}" width="{w}" height="{ALTO}" aria-hidden="true" fill="none">{s}</svg>'
def historia():
    s, n, tramos = [], 1, []
    for ne, (nombre, ids) in enumerate(ETAPAS):
        li = [(XL[i]["fecha"], CT[XL[i]["tipo"]], XL[i]["tipo"], XL[i]["titulo"], i) for i in ids] + ([(f, "prox", "Próxima fecha", x, "") for f, x in PROX] if ne == len(ETAPAS) - 1 else [])
        it = "".join(f'<li class="hito {"arr" if (n + k) % 2 else "aba"} {c}" style="--c:{n + k}" data-d="{e(XL[i]["detalle"] if i else "")}" data-e="{e(nombre)}">{dia_mes(f)}<p class="meta">{e(tp)}</p><h4>{e(ti)}</h4>' + (f'<a href="#{i}">Ver ese día<span class="skip">: {e(ti)}</span></a>' if i else "") + "</li>" for k, (f, c, tp, ti, i) in enumerate(li))
        s.append(f'<div class="etapa e{ne}"><h3 style="--c:{n};--n:{len(li)}">{e(nombre)}</h3><ol role="list">{it}</ol></div>'); tramos.append((ne, n, len(ids), len(li) - len(ids))); n += len(li)
    return f'<div class="historia" id="historia" style="--total:{n}" role="region" aria-label="Línea de tiempo por etapas" tabindex="0">{dibujo(tramos, n - 1)}{"".join(s)}</div>'

# Esquema del modelo de datos: cinco tablas unidas, contadas con casos reales. Los textos de cada caso salen de las tablas.
OB = tabla("modelo/obligaciones.csv")
CASOS = [("L-081", "La paralización de la mina"), ("L-069", "Las medidas del Tribunal"), ("L-038", "La emergencia agrícola")]
def esquema():
    ids = lambda t: [i for i in t.split("; ") if i]
    fuera = lambda u, t: f'<a href="{e(u)}" target="_blank" rel="noopener">{e(t)}{OT}</a>'
    punto = lambda t: t.rstrip(".") + "."
    XF = {x["id"]: x for x in F}
    def plazo(o):
        v = f'vence el {fecha(o["vence"])}' + (", según nuestro cálculo" if o["calculo_propio"] == "Sí" else "") if o["vence"] else ""
        return "Plazo: " + (o["plazo"][0].lower() + o["plazo"][1:]) + (f" ({v})" if v and o["calculo_propio"] == "Sí" else "")
    # clave, nombre, unión con la pieza anterior, qué guarda, para qué sirve, cómo se une, descarga
    P = [("fuente", "Fuente", "", "Cada documento, base de datos o nota que consultamos, con su enlace.", "Comprobar un hecho por tu cuenta.", "Su código (LB) aparece en la columna «fuente» de los hechos.", ("fuentes.csv", f"las {len(F)} fuentes")),
         ("hecho", "Hecho", "respalda un", "Algo que pasó, se decidió, se pidió o se dijo, con su fecha.", "Armar una cronología, o buscar por fecha, comuna o institución.", "Las columnas «fuente» y «tramite» lo unen con las otras tablas.", ("linea.csv", f"los {len(LT)} hechos")),
         ("tramite", "Trámite", "es parte de un", "Cada investigación, causa o medida: quién la lleva y en qué va.", "Saber qué sigue abierto y cuál es el próximo paso.", "Su código (T) aparece en los hechos, en las órdenes y en lo que falta.", ("tramites.csv", f"los {len(TR)} trámites")),
         ("orden", "Orden a la empresa", "puede dejar una", "Lo que una autoridad le ordenó hacer a la empresa y su plazo.", "Seguir los plazos y preguntar si se cumplió. Que un plazo venza no significa que se incumplió.", "La columna «tramite» dice de dónde viene cada orden.", ("obligaciones.csv", f"las {len(OB)} órdenes")),
         ("falta", "Lo que falta", "y deja ver", "Documentos y datos que buscamos y no encontramos, o que encontramos en parte.", "Pedir ese dato por la Ley de Transparencia al organismo que podría tenerlo.", "La columna «tramite» lo une con su trámite, cuando corresponde a uno.", ("faltan.csv", "la lista completa"))]
    s = ""
    for n_, (i, _) in enumerate(CASOS):
        x = XL[i]; ts = ids(x["tramite"])
        fs = [XF[k] for k in ids(x["fuente"])]; os_ = [o for o in OB if o["tramite"] in ts]; bs = [b for b in B if b["tramite"] in ts]
        filas_ = {"fuente": [(f["titulo"], fuera(f["enlace"], f["titulo"]) + f'. {e(f["institucion"])}. <span class="cod">{f["id"]}</span>') for f in fs],
                  "hecho": [(x["titulo"], f'<a href="#{i}">{e(x["titulo"])}</a>. {fecha(x["fecha"])}. <span class="cod">{i}</span>')],
                  "tramite": [(TR[t]["tramite"], fuera(TR[t]["enlace"], TR[t]["tramite"]) + f'. Estado: {e(TR[t]["estado"][0].lower() + TR[t]["estado"][1:])}. Lo lleva: {e(largo(TR[t]["organismo"]))}. <span class="cod">{t}</span>') for t in ts],
                  "orden": [(o["que_debe_hacer_la_empresa"], f'{fuera(o["enlace"], o["que_debe_hacer_la_empresa"])}. {e(punto(plazo(o)))} <span class="cod">{o["id"]}</span>') for o in os_],
                  "falta": [(b["que_falta"], f'<a href="#{b["id"]}">{e(b["que_falta"])}</a>. Podría tenerlo: {e(punto(b["organismo"]))} <span class="cod">{b["id"]}</span>') for b in bs]}
        vacio = {"orden": "No registramos órdenes a la empresa en este trámite", "falta": "No registramos algo que falte en este trámite"}
        cajas = paneles = ""
        for k, nom, une, guarda, sirve, col_, (arch, que) in P:
            v = filas_[k]; t = v[0][0] if v else vacio[k]
            cajas += (f'<li class="p-{k}">' + (f'<span class="une">{une}</span>' if une else "") + f'<button type="button" class="pieza{"" if v else " nada-aqui"}" data-p="{k}" aria-pressed="false" aria-controls="esq-{n_}-{k}"><b>{nom}</b><span>{e(t)}</span>'
                      + (f'<small>y {len(v) - 1} más</small>' if len(v) > 1 else "") + "</button></li>")
            paneles += (f'<div class="panel" id="esq-{n_}-{k}" data-p="{k}" hidden><h4>{nom}</h4><p>{guarda} <b>Te sirve para:</b> {sirve[0].lower() + sirve[1:]}</p>'
                        + (f'<p class="en-caso">En este ejemplo:</p><ul>{"".join(f"<li>{h}</li>" for _, h in v)}</ul>' if v else f'<p class="en-caso">{vacio[k]}.</p>')
                        + f'<p class="nota">{col_} <a href="{arch}" download>Descargar {que}</a>.</p></div>')
        s += f'<div class="caso-esq" data-caso="{n_}"{" hidden" if n_ else ""}><ol class="cadena" role="list">{cajas}</ol>{paneles}</div>'
    b_ = "".join(f'<button type="button" class="ley caso-b" data-caso="{k}" aria-pressed="{"false" if k else "true"}">{e(t)}</button>' for k, (_, t) in enumerate(CASOS))
    cf, ct = sum(bool(x["fuente"]) for x in LT), sum(bool(x["tramite"]) for x in LT)
    return f'''<div class="esq" id="esquema"><h3>Cómo se conectan los datos</h3>
<p class="intro">Cada planilla responde una pregunta. Unidas, te dejan ir desde un documento hasta lo que todavía falta saber. Elige un ejemplo y toca cada recuadro.</p>
<div class="leyenda" role="group" aria-label="Elige un ejemplo">{b_}</div>
{s}
<p class="esq-pista" id="esq-pista">Toca un recuadro para ver qué guarda y para qué te sirve.</p>
<p class="skip" id="aviso-esq" role="status"></p>
<p class="nota">No todo está conectado: {cf} de los {len(LT)} hechos se unen a un documento del catálogo y {ct}, a un trámite. Todos llevan su enlace. Es una primera versión: si lo ordenarías de otra forma, <a href="mailto:fundaciondatapublica@proton.me?subject=Los%20Bronces%3A%20idea%20para%20el%20modelo%20de%20datos">cuéntanos cómo</a>.</p></div>'''

GH = "https://github.com/fundaciondatapublica/los-bronces"

pagina = f'''<!DOCTYPE html>
<html lang="es-CL">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Contaminación del río Mapocho: qué pasó en Los Bronces · Data Pública</title>
<meta name="description" content="Cronología de la contaminación del río Mapocho y la mina Los Bronces, de Anglo American: {len(LT)} hechos con su fuente, datos para descargar y lo que falta por publicar.">
<link rel="canonical" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Fundación Data Pública">
<meta property="og:locale" content="es_CL">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="{NOMBRE}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{URL}compartir.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Cuenten la dura. {NOMBRE}. Cómo empezó y cómo sigue, paso a paso.">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#4C1D95">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/{css}">
<link rel="stylesheet" href="mapocho.css?v={huella("mapocho.css")}">
<script>if (location.search.indexOf("insertar") > -1) document.documentElement.className = "insertado";</script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#contenido">Saltar al contenido</a>
{nav}
<main id="contenido">
<header class="mp-hero">{rio}<div class="wrap">
<p class="campana"><b>Cuenten la dura</b><span>¿Con qué datos están decidiendo sobre el Mapocho?</span></p>
<p class="kicker">Vertimientos al río Mapocho · revisado el {dia}</p>
<h1><span>Los Bronces</span> <span>en el Mapocho:</span> <span>qué pasó y con</span> <span>qué datos se decidió</span></h1>
<p class="bajada">Seguimos los vertimientos de la mina Los Bronces, de Anglo American Sur, controlada por Anglo American: lo que ocurre en el río, lo que decide el Estado y cómo responde a quienes piden información.</p>
<p class="mp-atajos"><a class="btn" href="#recorrido">Ver la historia</a> <a class="btn btn-sec" href="#falta">Ver lo que falta</a> <a class="btn btn-sec" href="#usar">Trabajar con los datos</a></p>
</div></header>

<div class="guia" id="guia"><div class="wrap">
<details class="guia-ayuda"><summary>¿Qué puedo hacer aquí?</summary>
<ul class="guia-panel">
<li><a href="#recorrido"><b>Entender qué pasó</b><span>La historia en pocos pasos, para ponerte al día o contarla en clases.</span></a></li>
<li><a href="#dias" data-ver="comuna"><b>Buscar mi comuna</b><span>Hechos de {len({c for x in LT for c in x["comuna"].split("; ") if c})} comunas por ahora, para informar a tus vecinos o preguntar al municipio.</span></a></li>
<li><a href="#dias" data-ver="dec"><b>Revisar qué decidió el Estado</b><span>Cada decisión y su respaldo, para una nota, un oficio o una fiscalización.</span></a></li>
<li><a href="#fuentes" data-ver="q"><b>Encontrar un documento</b><span>{len(F)} fuentes con enlace, para citar o verificar.</span></a></li>
<li><a href="#falta"><b>Pedir lo que falta</b><span>{len(B)} datos por conseguir, para una solicitud de transparencia.</span></a></li>
<li><a href="#usar"><b>Crear algo con los datos</b><span>Planillas abiertas, para un gráfico, un mapa o una investigación.</span></a></li>
</ul></details>
<nav class="guia-partes" aria-label="Partes de esta página"><a href="#recorrido">Historia</a><a href="#falta">Lo que falta</a><a href="#dias">Día a día</a><a href="#manganeso">El agua</a><a href="#fuentes">Fuentes</a><a href="#usar">Usar los datos</a></nav>
</div></div>

<section class="mp-cifras" aria-label="Tres datos para empezar"><div class="wrap">
<ul><li><b>{num(max(v for _, v in nuevas))} mg/L</b> de manganeso en una muestra del {dpeor} en Los Almendros. Más arriba, junto a La Disputada, la DGA midió {dv(dmax):.0f} ese mismo día. La norma de riego es 0,2. <a href="https://repositoriodeis.minsal.cl/Publicaciones/vigilancia_calidad_de_aguas.html" target="_blank" rel="noopener">DGA y Ministerio de Salud{OT}</a></li>
<li><b>3 cargos</b> formuló la SMA contra la empresa el 17 de diciembre. {fte("L-027", "SMA")}</li>
<li><b>15 de enero</b> es la fecha hasta la que rige la paralización de la faena. {fte("L-081", "SMA")}</li></ul>
<p class="nota"><b>La muestra es de agua del río, no de la llave.</b> El Gobierno informa que el agua potable es segura en Lo Barnechea, Vitacura, Las Condes y el resto de la región. <a href="https://www.gob.cl/reportemapocho/" target="_blank" rel="noopener">Ver el estado del día en el Reporte Mapocho<span class="skip"> (se abre en otra pestaña)</span></a>.</p>
<p class="nota">Los procedimientos y las causas están en curso: ninguno es una condena.</p>
</div></section>

<section class="mp-hist" id="recorrido" aria-labelledby="t-hist"><div class="wrap">
<h2 id="t-hist">Cómo empezó y cómo sigue esta historia</h2>
<p class="intro">Estamos siguiendo el caso. Estos son sus momentos principales hasta el {dia}.</p>
</div>
<div class="recorrido"><div class="barra-h"><div class="wrap"><div class="mandos"><button type="button" class="btn btn-chico" id="repro">▶ Recorrer la historia</button><button type="button" class="btn btn-sec btn-chico" id="h-ant">← Anterior</button><button type="button" class="btn btn-sec btn-chico" id="h-sig">Siguiente →</button></div></div></div>
<div class="wrap"><label class="cursor">Avanza por la historia<input type="range" id="cursor" min="0" max="{sum(len(i) for _, i in ETAPAS) + len(PROX) - 1}" value="0"></label>
<div class="destacado" id="destacado" hidden></div></div>
{historia()}</div>
<p class="skip" id="aviso-hist" role="status"></p>
<div class="wrap"><p class="nota">¿Viste algo en el río? Puedes reportarlo en el <a href="https://ocdmapocho.cl/" target="_blank" rel="noopener">Observatorio Ciudadano Río Mapocho<span class="skip"> (se abre en otra pestaña)</span></a>, una iniciativa independiente de otras organizaciones.</p></div>
</section>

<section class="mp-falta" id="falta" aria-labelledby="t-falta"><div class="wrap">
<h2 id="t-falta">Esto es lo que falta. Ayúdanos a conseguirlo</h2>
<p class="intro">Buscamos {len(B)} documentos y datos sobre el Mapocho y no los encontramos, o solo encontramos una parte. Tampoco encontramos respuesta a {sinr} de los {nped} pedidos de información que registramos. Si tienes algo, mándalo. Si puedes pedirlo, pídelo.</p>
<ul class="faltan">{NL.join(faltan.split(NL)[:6])}</ul>
<details><summary>Ver los otros {len(B) - 6} que faltan</summary><ul class="faltan">{NL.join(faltan.split(NL)[6:])}</ul></details>
<h3 class="mp-quien">Qué puede hacer cada quien</h3>
<ul class="puertas">
<li><h4>Congreso</h4><p>Diputaciones y senadurías pueden pedir informes y antecedentes a los organismos del Estado. La Cámara, además, fiscaliza al Gobierno, y a su comisión investigadora las autoridades citadas deben entregarle la información que pida.</p><p class="nota"><a href="https://www.suseso.gob.cl/612/w3-propertyvalue-111325.html" target="_blank" rel="noopener">Ley 18.918, artículo 9{OT}</a> y <a href="https://cdn.digital.gob.cl/filer_public/ae/40/ae401a45-7e46-4ab7-b9d3-1f7cc5afa9d6/constitucion-politica-de-la-republica.pdf" target="_blank" rel="noopener">Constitución, artículo 52{OT}</a></p></li>
<li><h4>Municipios</h4><p>Reciben denuncias ambientales de sus vecinas y vecinos, las envían a la Superintendencia del Medio Ambiente y le piden cuenta de su trámite. También pueden actuar en tribunales por el daño ambiental en su comuna.</p><p class="nota"><a href="https://www.bcn.cl/leychile/navegar?idNorma=30667" target="_blank" rel="noopener">Ley 19.300, artículos 54 y 65{OT}</a></p></li>
<li><h4>Tribunal Ambiental</h4><p>Decide con lo que se presenta en la causa. Una organización con experiencia en la materia puede entregarle una opinión escrita, con abogado, dentro de los 30 días desde que se avisa que la demanda fue admitida.</p><p class="nota"><a href="https://www.bcn.cl/leychile/navegar?idNorma=1041361" target="_blank" rel="noopener">Ley 20.600, artículo 19{OT}</a></p></li>
<li><h4>Cualquier persona</h4><p>Puedes pedir información a un organismo público por la Ley de Transparencia. Tiene 20 días hábiles para responder, y puede sumar 10. Si no responde o se niega, tienes 15 días para reclamar ante el Consejo para la Transparencia.</p><p class="nota"><a href="https://iura.cl/20285/14" target="_blank" rel="noopener">Ley 20.285, artículos 14 y 24{OT}</a></p></li>
</ul>
<p class="mp-atajos"><a class="btn" href="mailto:fundaciondatapublica@proton.me?subject=Mapocho%3A%20quiero%20ayudar%20con%20lo%20que%20falta">Quiero ayudar</a> <a class="btn btn-sec" href="faltan.csv" download>Descargar la lista</a></p>
<p class="nota">«No encontramos» quiere decir solo eso: el documento puede existir y no estar a la vista. Al escribirnos, no incluyas datos personales ni de salud.</p>
</div></section>

<section class="mp-viz" id="dias" aria-labelledby="t-linea"><div class="wrap">
<h2 id="t-linea">Explora cada día</h2>
<p class="intro">Aquí están los {len(LT)} hechos registrados hasta ahora. En {sin} de las {ndec} decisiones no encontramos publicados los datos o documentos de respaldo. En otras {par} encontramos solo una parte.</p>
<div class="controles"><div class="leyenda" role="group" aria-label="Mostrar u ocultar tipos de hechos">{ley_t}</div>
<label class="actor">Quién actuó<select id="actor"><option value="">Todos</option>{actores}</select></label>
<label class="actor">Institución<select id="institucion"><option value="">Todas</option>{opciones_de("institucion")}</select></label>
<label class="actor">Comuna<select id="comuna"><option value="">Todas</option>{opciones_de("comuna")}</select></label></div>
<p class="nota">La comuna es donde ocurrió el hecho, o la del municipio que actuó. La mayoría de los hechos no corresponde a una sola comuna.</p>
<div class="linea-t" role="group" aria-label="Días. Usa las flechas para moverte entre ellos">{"".join(col)}</div>
<div class="jornadas" id="jornadas"><p class="skip" id="aviso-dia" role="status"></p>
<div class="pasos"><button type="button" class="btn btn-sec btn-chico" id="ant">← Día anterior</button><button type="button" class="btn btn-sec btn-chico" id="sig">Día siguiente →</button><button type="button" class="btn btn-sec btn-chico" id="todo" aria-expanded="false">Ver todo en una lista</button><button type="button" class="btn btn-sec btn-chico" id="volver">↑ Volver a los días</button></div>
{"".join(det)}</div>
<p class="solo-insertado">Fuente: <a href="{URL}" target="_blank" rel="noopener">Fundación Data Pública, fundaciondatapublica.org/mapocho</a> · {dia} · CC BY-SA 4.0</p>
</div></section>
{extra}
<section class="mp-mn" id="manganeso" aria-labelledby="t-mn"><div class="wrap dos">
<div><h2 id="t-mn">Una muestra del {dpeor} marcó {veces} veces el máximo de manganeso en 30 años</h2>
<p>Es lo que muestran las mediciones de la DGA en Los Almendros, un punto del Mapocho en Lo Barnechea. Entre {a0} y {a1} se tomaron ahí {len(antes)} muestras.</p>
<p class="nota">Una muestra no muestra necesariamente el máximo del día. Son datos preliminares de manganeso total, publicados por el <a href="https://repositoriodeis.minsal.cl/Publicaciones/vigilancia_calidad_de_aguas.html" target="_blank" rel="noopener">Ministerio de Salud y la DGA</a>. El valor habitual es la mediana. El gráfico llega al {fecha(nuevas[-1][0])}. La medición más reciente que publicó el laboratorio de la DGA en este punto es del {fecha(dult["fecha"])}: {f"{dv(dult):.2f}".replace(".", ",")} mg/L. <a href="manganeso.csv" download>Descargar la serie</a>.</p>
<p><b>Más arriba el valor fue mayor.</b> El {fecha(dmax["fecha"])}, en la confluencia con el estero La Disputada, la DGA midió {dv(dmax):.0f} mg/L. <a href="manganeso-dga.csv" download>Descargar las {len(DGA)} muestras de la DGA</a> o <a href="https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/" target="_blank" rel="noopener">ver los informes en su sitio{OT}</a>.</p></div>
<figure class="barras mn"><figcaption><b>Manganeso en Los Almendros</b><br>En miligramos por litro</figcaption>
<p class="grupo">Antes, entre {a0} y {a1}</p>{mn_ref}<p class="grupo">Desde el primer rebalse</p>{mn_nue}</figure>
</div></section>

<section class="mp-fuentes" id="fuentes" aria-labelledby="t-viz"><div class="wrap">
<h2 id="t-viz">Las fuentes, por tema</h2>
<p class="intro">{len(F)} documentos, bases de datos y notas de prensa. Busca una palabra o elige una marca.</p>
<div class="buscador"><label>Buscar en las fuentes<input id="q" type="search" placeholder="Por ejemplo: manganeso, riego, alerta"></label><label>Tema<select id="tema"><option value="">Todos los temas</option>{opciones}</select></label></div>
<p id="cuenta" role="status">{len(F)} fuentes</p>
<div class="leyenda" role="group" aria-label="Mostrar u ocultar tipos de fuente">{leyenda}</div>
<div class="cauces">{"".join(filas)}</div>
<div class="detalle" id="detalle" aria-live="polite"><p>Elige una marca para ver de qué se trata.</p></div>
<ul class="fuentes" id="lista">{lista}</ul>
<button type="button" class="btn btn-sec" id="mas" hidden>Ver las {len(F)} fuentes</button>
</div></section>

<section class="mp-caso" aria-labelledby="t-caso"><div class="wrap dos">
<div><p class="kicker">Preguntas que deja la línea de tiempo</p><h2 id="t-caso">¿Con qué se comparó el agua para volver a regar?</h2>
<p>El 26 de diciembre se autorizó regar de nuevo con agua del Mapocho. La autoridad explicó que el cobre y el manganeso no superaban lo que el río ha registrado históricamente.</p>
<p>Otra referencia posible es la norma de riego. Según ACHIPIA, la agencia de inocuidad alimentaria, ambos metales la superaban en la muestra del 25 de diciembre.</p>
<p>El río ya superaba a menudo esa norma: en Los Almendros, lo hacía en {sobre} de {len(antes)} muestras de manganeso anteriores a la crisis.</p>
<p>Las dos comparaciones son útiles y responden preguntas distintas: una dice si el río volvió a su estado habitual, y la otra, si cumple el estándar para regar. No encontramos publicada la razón para elegir la primera.</p>
<p class="nota">Superar la norma de riego no equivale a un riesgo para la salud, según la misma ACHIPIA. El cadmio estaba en 10 % de su límite. Fuentes: <a href="https://dga.mop.gob.cl/dga-deja-sin-efecto-orden-de-cierre-de-bocatomas-del-rio-san-francisco-y-de-cauces-canales-o-sistemas-que-reciben-sus-aportes/" target="_blank" rel="noopener">DGA</a> y <a href="https://www.achipia.gob.cl/wp-content/uploads/2026/12/Minuta-Tecnica-N%C2%B015_-seguimiento-de-los-riesgos-agronomicos-y-de-inocuidad-evento-Los-Bronces.pdf" target="_blank" rel="noopener">ACHIPIA, minuta 15 (PDF)</a>.</p></div>
<figure class="barras"><figcaption><b>Metales en la bocatoma Las Mercedes</b><br>25 de diciembre, 05:40, en miligramos por litro</figcaption>
<div class="b"><span>Manganeso</span><div class="pista"><i style="width:78%"></i><u></u></div><b>0,31</b></div>
<div class="b"><span>Cobre</span><div class="pista"><i style="width:72.5%"></i><u></u></div><b>0,29</b></div>
<p class="norma">La línea marca la norma de riego: 0,20 para ambos.</p></figure>
</div></section>

<section class="mp-metodo" id="metodo" aria-labelledby="t-met"><div class="wrap">
<h2 id="t-met">Cómo lo hicimos</h2>
<div class="intro"><p>Cada hecho enlaza a un documento oficial o a una nota de prensa, y dice cuál de los dos es. Las citas son textuales. Solo incluimos dichos de personas que ejercen un cargo público, de cualquier sector. Cuando las fuentes se contradicen, lo decimos.</p>
<p>Que dos hechos aparezcan juntos no significa que uno cause el otro. Los procedimientos y las causas están en curso: ninguno es una condena. «No encontramos» quiere decir solo eso, porque un documento puede existir y no estar a la vista.</p></div>
<p class="nota">¿Viste un error, tienes un dato <a href="#falta">de los que faltan</a> o falta un hecho? <a href="#usar">Mira cómo aportar</a> o <a href="mailto:fundaciondatapublica@proton.me?subject=Los%20Bronces%3A%20correcci%C3%B3n">escríbenos</a>. Lo revisamos.</p>
</div></section>
<section class="mp-metodo" id="aporte" aria-labelledby="t-aporte"><div class="wrap">
<h2 id="t-aporte">Qué aportamos a una conversación más amplia</h2>
<div class="intro"><p>Instituciones, vecinas, vecinos e investigadores están reuniendo información sobre el Mapocho. Cada registro atiende una necesidad distinta y ninguno alcanza por sí solo. El nuestro sigue una pregunta: qué se decidió, con qué datos y qué falta por publicar.</p>
<p>Si buscas otra cosa, quizás te sirva más uno de estos:</p></div>
<ul class="lista">
<li><b>Saber cómo está hoy el agua y qué recomienda la autoridad:</b> <a href="https://www.gob.cl/reportemapocho/" target="_blank" rel="noopener">Reporte Mapocho, del Gobierno{OT}</a>.</li>
<li><b>Leer los documentos de la fiscalización:</b> <a href="https://snifa.sma.gob.cl/Sancionatorio/Ficha/4797" target="_blank" rel="noopener">expediente de la Superintendencia del Medio Ambiente{OT}</a>.</li>
<li><b>Reportar lo que viste en tu barrio o ver el mapa de reportes:</b> <a href="https://ocdmapocho.cl/" target="_blank" rel="noopener">Observatorio Ciudadano Río Mapocho{OT}</a>.</li>
<li><b>Conocer la historia de la mina, con mapa y mediciones:</b> <a href="https://losbronces.sebastianaraos.dev/" target="_blank" rel="noopener">Expediente Los Bronces, de Sebastián Araos{OT}</a>.</li>
</ul>
<p class="nota">Son iniciativas independientes de la fundación. Enlazarlas no significa que trabajen con nosotros. Si llevas otro registro, escríbenos y lo sumamos a las fuentes. Los datos que publicamos también se pueden usar en el tuyo.</p>
</div></section>
<section class="mp-usar" id="usar" aria-labelledby="t-usar"><div class="wrap">
<h2 id="t-usar">Trabaja con estos datos</h2>
<p class="intro">Son abiertos: puedes usarlos, corregirlos y completarlos, con <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.es" target="_blank" rel="noopener">licencia CC BY-SA 4.0{OT}</a>.</p>
<ul class="puertas">
<li><h3>Descarga</h3><p>Planillas en CSV, listas para abrir.</p><p><a href="linea.csv" download>Hechos</a> · <a href="fuentes.csv" download>Fuentes</a> · <a href="tramites.csv" download>Trámites</a> · <a href="obligaciones.csv" download>Órdenes a la empresa</a> · <a href="manganeso.csv" download>Manganeso desde 1995</a> · <a href="faltan.csv" download>Lo que falta</a></p></li>
<li><h3>Corrige</h3><p>Avísanos si un hecho, una cifra o un enlace tiene un error.</p><p><a href="{GH}/issues/new?template=1-corregir.yml" target="_blank" rel="noopener">Corregir un dato en GitHub{OT}</a></p></li>
<li><h3>Completa</h3><p>Hay {len(B)} datos que buscamos y no encontramos. Quizás tienes uno.</p><p><a href="{GH}/issues/new?template=2-documento.yml" target="_blank" rel="noopener">Aportar un documento en GitHub{OT}</a></p></li>
<li><h3>Reutiliza</h3><p>El repositorio trae el método, el diccionario de datos y la guía para colaborar.</p><p><a href="{GH}" target="_blank" rel="noopener">Ir al repositorio en GitHub{OT}</a></p></li>
</ul>
<p class="nota">Para usar los formularios necesitas una cuenta de GitHub, y lo que escribas ahí es público: no incluyas datos personales ni de salud. Si prefieres, escríbenos a <a href="mailto:fundaciondatapublica@proton.me?subject=Los%20Bronces%3A%20aporte">fundaciondatapublica@proton.me</a>.</p>
{esquema()}
<details><summary>Cómo citar o insertar en tu sitio</summary><div class="usos">
<div><h3>Cita</h3><pre id="c-cita" tabindex="0">{e(CITA)}</pre><button type="button" class="btn btn-sec btn-chico" data-copiar="c-cita">Copiar cita</button> <button type="button" class="btn btn-sec btn-chico" data-copiar="c-bib">Copiar BibTeX</button><pre id="c-bib" hidden>{e(bib)}</pre></div>
<div><h3>Insertar</h3><pre id="c-ins" tabindex="0">{e(insertar)}</pre><button type="button" class="btn btn-sec btn-chico" data-copiar="c-ins">Copiar código</button></div>
</div></details>
</div></section>
</main>
{pie}
<div class="skip" id="aviso" role="status"></div>
<script type="application/json" id="datos">{json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")}</script>
<script src="mapocho.js?v={huella("mapocho.js")}"></script>
</body>
</html>
'''
(S / "mapocho" / ("vista-previa.html" if extra else "index.html")).write_text(pagina, encoding="utf-8")
for a, b in (("linea", "../linea-de-tiempo/linea"), ("fuentes", "fuentes"), ("faltan", "brechas"), ("tramites", "../tramites/tramites"), ("obligaciones", "../modelo/obligaciones"), ("manganeso", "../datos/manganeso-los-almendros"), ("manganeso-dga", "../datos/manganeso-informes-dga")):
    (S / f"mapocho/{a}.csv").write_bytes(b"\xef\xbb\xbf" + (R / f"catalogo/{b}.csv").read_bytes())
print(len(LT), "hechos,", len(F), "fuentes,", len(B), "faltantes;", n)

# Bloque de la portada: cinco momentos sobre el río y tres entradas. Se escribe entre las marcas de index.html.
MOM = [("L-003", "Primer rebalse de solución ácida"), ("L-027", "La SMA formula tres cargos"), ("L-034", "Manganeso: 32,4 mg/L en una muestra"), ("L-077", "Se autoriza volver a regar"), ("L-081", "Sigue la paralización, hasta el 15 de enero")]
cy = lambda x: 45 + 20 * math.sin(x / 170 + .4)
curso = "M" + " L".join(f"{x} {cy(x):.1f}" for x in range(-900, 1981, 10))
puntos = "".join(f'<circle cx="{216 * i + 14}" cy="{cy(216 * i + 14):.1f}" r="10" fill="#F6F3EC" stroke="#1E1B14" stroke-width="5"/>' for i in range(5))
momentos = "".join(f'<li><a href="/mapocho/#{i}">{dia_mes(XL[i]["fecha"])}<span>{e(tx)}</span></a></li>' for i, tx in MOM)
bloque = f'''<!-- mapocho-portada:inicio (lo escribe _herramientas/mapocho.py) -->
        <section class="seccion caso" id="mapocho" aria-labelledby="caso-t">
            <div class="wrap">
                <div class="seccion-cab">
                    <div>
                        <span class="folio">Proyecto en curso · {dia}</span>
                        <h2 id="caso-t">Los Bronces en el Mapocho: qué pasó y con qué datos se decidió</h2>
                    </div>
                    <p><b>Cuenten la dura: ¿con qué datos están decidiendo sobre el Mapocho?</b> Seguimos los vertimientos de la mina al río y lo que decide el Estado. Cada hecho lleva a su fuente.</p>
                </div>
                <svg class="caso-rio" viewBox="0 0 1080 90" aria-hidden="true" fill="none"><path d="{curso}" stroke="#0E6E86" stroke-width="30"/>{puntos}</svg>
                <ol class="caso-momentos" role="list">{momentos}</ol>
                <div class="capas tres">
                    <article class="capa destacada"><h3>Recorre la historia</h3><p>{len(LT)} hechos, día por día: el río, las decisiones y las preguntas sin respuesta.</p><a href="/mapocho/">Ver la línea de tiempo →</a></article>
                    <article class="capa"><h3>Usa los datos</h3><p>Los hechos, las fuentes y 30 años de mediciones de manganeso, en planillas abiertas.</p><a href="/mapocho/#usar">Descargar →</a></article>
                    <article class="capa"><h3>Trabaja con nosotros</h3><p>Corrige un dato, aporta un documento o ayuda a encontrar los {len(B)} que faltan.</p><a href="{GH}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener">Colaborar en GitHub →{OT}</a></article>
                </div>
                <p class="nota">Las investigaciones y las causas están en curso: ninguna es una condena.</p>
            </div>
        </section>
        <!-- mapocho-portada:fin -->'''
if not extra:
    nuevo, n = re.subn(r"<!-- mapocho-portada:inicio.*?<!-- mapocho-portada:fin -->", lambda _: bloque, inicio, flags=re.S)
    assert n == 1, "Faltan las marcas mapocho-portada en index.html"
    (S / "index.html").write_text(nuevo, encoding="utf-8")
    # El mapa del sitio dice a los buscadores cuándo cambió la página.
    import subprocess
    subprocess.run([sys.executable, str(S / "_herramientas" / "buscadores.py")])
