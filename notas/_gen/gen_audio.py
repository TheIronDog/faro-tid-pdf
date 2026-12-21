#!/usr/bin/env python3
"""FARO TID · página de audio para compartir (mismo formato que las páginas por nota).

Uso:
  python3 gen_audio.py config-audio-AAAA-MM-DD.json
Config: fecha, numero, slug, bloque, titulo, sub, duracion, mp3 (ruta local),
        guion (archivo «pausa|texto» del audio), reemplazos {fonética: escrito},
        fuente (html), edicion_web.
Escribe notas/AAAA-MM-DD/<slug>.html, audio/<slug>.mp3 y og/<slug>.png.
"""
import json, sys, os, shutil, datetime, subprocess
import gen_notas as G

cfg = json.load(open(sys.argv[1]))
base = cfg.get('base', 'https://theirondog.github.io/faro-tid-pdf/notas')
y, m, d = map(int, cfg['fecha'].split('-'))
fecha_txt = f'{G.DIAS[datetime.date(y, m, d).weekday()].capitalize()} {d} {G.MESES[m-1]} {y} · N.º {cfg["numero"]}'
out = os.path.join(G.ROOT, cfg['fecha'])
for s in ('audio', 'og'):
    os.makedirs(os.path.join(out, s), exist_ok=True)
slug = cfg['slug']
shutil.copy(cfg['mp3'], os.path.join(out, 'audio', slug + '.mp3'))
url = f'{base}/{cfg["fecha"]}/{slug}.html'
og = f'{base}/{cfg["fecha"]}/og/{slug}.png'

lineas = []
for ln in open(cfg['guion'], encoding='utf-8'):
    if '|' not in ln:
        continue
    t = ln.split('|', 1)[1].strip()
    for a, b in cfg.get('reemplazos', {}).items():
        t = t.replace(a, b)
    lineas.append(t)

CSS_AUD = ('<style>.player{background:#fff;border:1px solid #EADFD6;border-radius:18px;padding:18px;margin:18px 0 8px}'
           '.player .k{font-family:"Space Mono",monospace;font-size:11px;letter-spacing:.06em;color:#C2366F}'
           '.player .tt{font-family:Poppins,sans-serif;font-weight:700;font-size:19px;color:#2A1200;margin:4px 0 2px}'
           '.player .dd{font-family:"Space Mono",monospace;font-size:11.5px;color:#6B5446;margin-bottom:12px}'
           '.player audio{width:100%;height:48px}'
           '.transc summary{min-height:44px;display:flex;align-items:center;cursor:pointer;font-family:Poppins,sans-serif;font-weight:600;font-size:15px;color:#592001}'
           '.transc p{font-size:16px;line-height:1.6;margin:0 0 10px}'
           '.nota-t{font-size:12.5px;color:#6B5446;margin:4px 0 14px}</style>')

cuerpo = [
    CSS_AUD,
    '<div class="nav"><a href="index.html">← Las 5 de hoy</a><span>FARO EN AUDIO</span></div><div class="regla"></div>',
    f'<div>{G.tag(cfg["bloque"])}</div><p class="desc">{G.BLOQUES[cfg["bloque"]][2]}</p>',
    f'<h1>{G.esc(cfg["titulo"])}</h1><p class="desc" style="font-size:16px">{G.esc(cfg["sub"])}</p>',
    f'<div class="player"><div class="k">NUEVO · FARO EN AUDIO</div>'
    f'<div class="dd">{cfg["duracion"]} MIN · ESPAÑOL</div>'
    f'<audio controls preload="metadata" src="audio/{slug}.mp3">Tu navegador no reproduce audio. <a href="audio/{slug}.mp3">Descargar el mp3</a>.</audio></div>',
    '<details class="transc"><summary>Leer lo que dice el audio ↓</summary><p class="nota-t">Las citas son traducción de FARO; el original está en la fuente.</p>'
    + ''.join(f'<p>{G.esc(t)}</p>' for t in lineas) + '</details>',
    f'<p class="fuente">Fuente: {cfg["fuente"]}</p>',
    G.compartir(url, cfg['titulo'] + ' · FARO en audio'),
    f'<a class="btn2" href="{cfg["edicion_web"]}" target="_blank" rel="noopener">Ver la edición completa del día</a>',
]
open(os.path.join(out, slug + '.html'), 'w').write(
    G.pagina(cfg['titulo'] + ' · FARO en audio', cfg['sub'], url, og, ''.join(cuerpo), fecha_txt))

perro = os.path.join(G.ROOT, 'assets', 'perro.gif')
oh = os.path.join(out, 'og', slug + '.og.html')
open(oh, 'w').write(f'''<!doctype html><html><head><meta charset="utf-8">{G.FONTS}<style>
*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:627px;background:{G.CRE};font-family:'Libre Franklin';overflow:hidden}}
.c{{position:absolute;inset:0;padding:54px 64px}}.top{{display:flex;justify-content:space-between;align-items:center}}
.m{{font-family:Poppins;font-weight:800;font-size:40px;color:{G.BR}}}.m b{{color:{G.PKD}}}
.k{{font-family:'Space Mono';font-size:24px;letter-spacing:.06em;color:{G.PKD}}}
.r{{height:4px;background:{G.BR};margin:26px 0 96px}}
.row{{display:flex;align-items:center;gap:40px}}
.p{{flex:none;width:170px;height:170px;border-radius:50%;background:{G.BR};display:flex;align-items:center;justify-content:center}}
.t{{font-family:Poppins;font-weight:800;font-size:68px;line-height:1.05;color:{G.BR}}}
.d{{font-family:'Space Mono';font-size:26px;color:{G.MUT};margin-top:14px}}
.b{{position:absolute;left:64px;right:64px;bottom:40px;display:flex;justify-content:space-between;align-items:flex-end;font-family:'Space Mono';font-size:20px;color:{G.MUT};letter-spacing:.04em}}
.b img{{height:74px;mix-blend-mode:multiply}}
</style></head><body><div class="c"><div class="top"><div class="m">FARO <b>TID</b></div><div class="k">FARO EN AUDIO</div></div><div class="r"></div>
<div class="row"><div class="p"><svg width="70" height="70" viewBox="0 0 16 16"><path d="M4 2.5v11l9.5-5.5z" fill="#fff"/></svg></div>
<div><div class="t">{G.esc(cfg["titulo"])}</div><div class="d">{cfg["duracion"]} MIN · ESCUCHALO EN TU CELULAR</div></div></div></div>
<div class="b"><span>{fecha_txt.upper()} · TID ACADEMY</span><img src="{perro}"></div></body></html>''')
jobs = os.path.join(out, 'og', 'jobs-audio.json')
json.dump([[oh, os.path.join(out, 'og', slug + '.png')]], open(jobs, 'w'))
subprocess.run(['node', os.path.join(G.HERE, 'og.js'), jobs], check=True)
print('ok', url)
