#!/usr/bin/env python3
"""Deja el sitio listo para los buscadores: arma sitemap.xml y revisa cada página.

Uso:  python3 _herramientas/buscadores.py            arma el mapa y revisa
      python3 _herramientas/buscadores.py --avisar   además avisa a los buscadores que usan IndexNow (Bing y otros; Google no lo usa)

Una campaña nueva no necesita configurar nada: basta su carpeta con index.html (por ejemplo, /campana/)
que cumpla lo que revisa este programa. Entra sola al mapa. Para que una página no aparezca: <meta name="robots" content="noindex">.
"""
import json, pathlib, re, subprocess, sys, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

S = pathlib.Path(__file__).resolve().parent.parent
WEB = "https://fundaciondatapublica.org/"
hoy = f"{datetime.now(ZoneInfo('America/Santiago')):%Y-%m-%d}"
git = lambda *a: subprocess.run(["git", "-C", str(S), *a], capture_output=True, text=True)
mapa = S / "sitemap.xml"
antes = dict(re.findall(r"<loc>(.*?)</loc>\s*<lastmod>(.*?)</lastmod>", mapa.read_text(encoding="utf-8"))) if mapa.exists() else {}
paginas, errores, titulos = [], [], {}
inicio = (S / "index.html").read_text(encoding="utf-8")
for f in git("ls-files", "--cached", "--others", "--exclude-standard", "*.html").stdout.split():
    t = (S / f).read_text(encoding="utf-8")
    if re.search(r'<meta name="robots" content="[^"]*noindex', t) or "google-site-verification:" in t:
        continue
    url = WEB + re.sub(r"(^|/)index\.html$", r"\1", f)
    uno = lambda p: (re.findall(p, t, re.S) or [""])[0].strip()
    titulo, desc = uno(r"<title>(.*?)</title>"), uno(r'<meta name="description" content="(.*?)"')
    faltan = [n for n, bien in (
        ("título", titulo), ("descripción de 50 a 200 caracteres", 50 <= len(desc) <= 200),
        ("dirección canónica igual a " + url, uno(r'<link rel="canonical" href="(.*?)"') == url),
        ("idioma", re.search(r'<html lang="es', t)), ("un solo h1", len(re.findall(r"<h1[\s>]", t)) == 1),
        ("imagen para compartir", f == "privacidad.html" or uno(r'<meta property="og:image" content="(.*?)"')),
        ("enlace desde la portada", f == "index.html" or re.search(r'href="/?' + re.escape(url[len(WEB):]), inicio)),
        ("título distinto al de las otras páginas", titulo not in titulos)) if not bien]
    for bloque in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try: json.loads(bloque)
        except ValueError: faltan.append("datos estructurados que se puedan leer")
    titulos[titulo] = f
    errores += [f"{f}: falta {x}" for x in faltan]
    igual = git("diff", "--quiet", "HEAD", "--", f).returncode == 0 and git("ls-files", "--error-unmatch", f).returncode == 0
    paginas.append((url, antes[url] if igual and url in antes else hoy))
paginas.sort(key=lambda x: (x[0] != WEB, x[0]))
mapa.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{d}</lastmod>\n  </url>\n" for u, d in paginas) + "</urlset>\n", encoding="utf-8")
print("\n".join(f"{d}  {u}" for u, d in paginas))
print("\n".join(errores) or "Todas las páginas cumplen")
if "--avisar" in sys.argv:
    clave = next(p.stem for p in S.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem))
    nuevas = [u for u, d in paginas if d == hoy]
    if nuevas:
        cuerpo = json.dumps({"host": WEB.split("/")[2], "key": clave, "keyLocation": f"{WEB}{clave}.txt", "urlList": nuevas}).encode()
        r = urllib.request.urlopen(urllib.request.Request("https://api.indexnow.org/indexnow", cuerpo, {"Content-Type": "application/json; charset=utf-8"}), timeout=30)
        print("Aviso enviado:", r.status, len(nuevas), "páginas")
sys.exit(bool(errores))
