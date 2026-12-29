#!/usr/bin/env python3
"""Genera las imágenes para compartir desde mapocho/index.html. Uso: python3 _herramientas/mapocho-redes.py CARPETA_DE_PIEZAS"""
import functools, http.server, pathlib, re, subprocess, sys, tempfile, threading
S = pathlib.Path(__file__).resolve().parent.parent; P = pathlib.Path(sys.argv[1])
h = (S / "mapocho/index.html").read_text(encoding="utf-8")
b = lambda r: re.search(r, h, re.S)
rio, lt, mn = b(r'<svg class="rio".*?</svg>')[0], b(r'(<div class="linea-t".*?</div>)\n<div class="jornadas"')[1], b(r'<figure class="barras mn">.*?</figure>')[0]
total = b(r'<h2 id="t-linea">(\d+) hechos')[1]; titular = b(r'<h2 id="t-mn">(.*?)</h2>')[1]
ley = "".join(f'<span><i class="{a}"></i>{t}</span>' for a, t in re.findall(r'<button type="button" class="ley lt".*?><i class="(\w+)"></i>(.*?) <b>', h))
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), type("H", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None, "__init__": functools.partialmethod(http.server.SimpleHTTPRequestHandler.__init__, directory=str(S))}))
threading.Thread(target=srv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{srv.server_port}"
cab = f'<!DOCTYPE html><html lang="es-CL"><meta charset="utf-8"><link rel="stylesheet" href="/assets/site.css"><link rel="stylesheet" href="/mapocho/mapocho.css"><style>body{{overflow:hidden;position:relative}}h1{{font-weight:900;letter-spacing:-.035em;color:var(--violeta);line-height:1}}.rio{{display:block!important}}.x{{position:absolute;inset:72px}}.f{{position:absolute;left:72px;right:72px;bottom:56px;display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:29px}}.f img{{height:56px}}.camp{{display:inline-block;background:var(--violeta);color:#fff;font-weight:900;font-size:36px;line-height:1;padding:12px 18px 14px;margin-bottom:26px}}'
CAMP = "<div class=camp>Cuenten la dura</div>"
pie = '<div class="f"><img src="/assets/imagotipo.svg"><span>fundaciondatapublica.org/mapocho</span></div>'
h1 = "<h1>Los Bronces<br>en el Mapocho:<br>qué pasó y con<br>qué datos se decidió</h1>"
piezas = {
 "og": (1200, 630, S / "mapocho/compartir.png", cab + "body{width:1200px;height:630px}.rio{width:400px;height:630px}.camp{position:absolute;left:60px;top:44px;font-size:30px}h1{position:absolute;left:60px;top:120px;font-size:68px}p{position:absolute;left:60px;top:412px;font-size:32px}.f{left:60px;right:60px;bottom:46px;font-size:26px}</style>" + rio + CAMP + h1 + f"<p><b>{total} hechos</b> día por día, cada uno con su fuente</p>" + pie),
 "linea": (1080, 1350, P / "imagen-feed-linea.png", cab + "body{width:1080px;height:1350px}h1{font-size:88px}p{font-size:34px;margin:28px 0 30px}.l{display:grid;grid-template-columns:1fr 1fr;gap:16px;font-size:28px}.l span{display:flex;gap:14px;align-items:center}.l i{width:26px!important;height:26px!important}.linea-t{display:flex!important;margin-top:56px}.dia{font-size:15px!important}.dia i,.l i{display:inline-block;width:23px;height:23px}.pila{gap:12px}</style><div class=x>" + CAMP + h1 + f"<p><b>{total} hechos</b>, día por día. Cada uno con su fuente.</p><div class=l>{ley}</div>{lt}</div>" + pie),
 "mn": (1080, 1350, P / "imagen-feed-manganeso.png", cab + "body{width:1080px;height:1350px}h1{font-size:58px;margin-bottom:28px}.barras{font-size:28px;padding:22px 36px}.barras figcaption{font-size:31px;margin-bottom:12px}.mn .grupo{font-size:24px}.mn .b{grid-template-columns:8.2em 1fr 2.6em;margin-bottom:12px}.pista{height:30px}p.k{font-size:32px;font-weight:700;margin-bottom:12px}p.n{font-size:25px;color:var(--tinta-2);margin-top:22px}</style><div class=x>" + CAMP + "<p class=k>Los Bronces en el Mapocho</p><h1>" + titular + "</h1>" + mn + "<p class=n>Río Mapocho en Los Almendros, Lo Barnechea. Datos preliminares de la DGA, publicados por el Ministerio de Salud.</p></div>" + pie)}
def saca(k):
    w, a, dest, t = piezas[k]; f = S / f"_pieza-{k}.html"; f.write_text(t, encoding="utf-8")
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=4000", f"--user-data-dir={d}", f"--window-size={w},{a}", f"--screenshot={dest.resolve()}", f"{base}/{f.name}"], capture_output=True, timeout=45)
    finally: f.unlink()
hs = [threading.Thread(target=saca, args=(k,)) for k in piezas]; [x.start() for x in hs]; [x.join() for x in hs]; print("Listas:", *[str(v[2]) for v in piezas.values()], sep="\n")
