#!/usr/bin/env python3
"""FARO TID · una página por nota (piloto «Las 5 de hoy», ES).

Uso:
  python3 gen_notas.py config-2026-12-21.json [--base URL]

Lee la edición archivada (faro-tid.html del día), toma las notas que lista la
config y escribe en notas/AAAA-MM-DD/:
  index.html            «Las 5 de hoy» (portada de las páginas)
  <slug>.html           una página por nota, con etiquetas OG propias
  og/<slug>.png         tarjeta para compartir 1200×627 (la arma og.js)
  img/                  imágenes de la nota (gráficos) copiadas de la edición
Las páginas son HTML estático, celular primero, sin JavaScript de terceros.
"""
import json, sys, os, re, shutil, html, urllib.parse
from bs4 import BeautifulSoup

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # notas/
BR, PK, PKD, ARE, CRE, INK, MUT = '#592001', '#FF7BAC', '#C2366F', '#F6EFE6', '#FAF8F6', '#2A1200', '#6B5446'
BLOQUES = {
    'c': ('01', 'CorporAIte', 'Empresas y mercados: cómo la IA cambia negocios, inversiones y estrategias.'),
    'h': ('02', 'HumAInity', 'Personas y trabajo: talento, liderazgo y organización frente a la IA.'),
    'm': ('03', 'MAIchines', 'Modelos, chips, lenguajes e infraestructura que mueven la IA.'),
    'v': ('04', 'SingulAIrity People', 'Lo que dicen los líderes que marcan el rumbo de la IA.'),
}
SUSCRIBIR = 'https://faro-tid.beehiiv.com/subscribe'
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@600;700;800&family=Libre+Franklin:wght@400;600&family=Space+Mono&display=swap" rel="stylesheet">')
MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
DIAS = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo']


def ai(name):
    a, b = name.split('AI', 1)
    return f'{a}<span class="ai">AI</span>{b}'


def tag(k):
    return f'<span class="tag">{ai(BLOQUES[k][1])}</span>'


def esc(s):
    return html.escape(s, quote=True)


def plain(s):
    return re.sub(r'\s+', ' ', BeautifulSoup(s, 'html.parser').get_text()).strip()


def parse_nota(soup, nid, edicion_dir, out_img):
    art = soup.find('article', id=nid)
    if art is None:
        sys.exit(f'ERROR: no está la nota {nid} en la edición')
    titulo = art.find('h3').get_text().strip()
    eyebrow = art.find(class_='eyebrow').get_text().strip()
    org = art.find(class_='c-org')
    org = org.get_text().strip() if org else ''
    # cuerpo: un párrafo por cada «<b>Etiqueta.</b>»
    paras = []
    sint = art.find(class_='sint')
    fuentes = sint.find_all('p') if sint else art.find_all('p', recursive=False)
    for p in fuentes:
        raw = p.decode_contents()
        partes = re.split(r'(?=<b>)', raw)
        for x in partes:
            x = x.strip()
            if plain(x):
                paras.append(x)
    img = art.find('img')
    imgsrc = imgalt = None
    if img is not None:
        src = os.path.join(edicion_dir, img['src'])
        if os.path.exists(src):
            os.makedirs(out_img, exist_ok=True)
            shutil.copy(src, os.path.join(out_img, os.path.basename(src)))
            imgsrc, imgalt = 'img/' + os.path.basename(src), img.get('alt', '')
    src_html = re.sub(r'^\s*Fuente:\s*', '', art.find(class_='src').decode_contents())
    src_html = re.sub(r'<a ', '<a target="_blank" rel="noopener" ', src_html)
    return dict(titulo=titulo, eyebrow=eyebrow, org=org, paras=paras, img=imgsrc, imgalt=imgalt, fuente=src_html)


CSS = f'''
*{{box-sizing:border-box}}html{{-webkit-text-size-adjust:100%}}
body{{margin:0;background:{CRE};color:{INK};font-family:'Libre Franklin',Helvetica,Arial,sans-serif;font-size:17px;line-height:1.6}}
a{{color:{BR}}}
.wrap{{max-width:640px;margin:0 auto;padding:0 18px}}
.top{{background:#fff;border-bottom:3px double {BR}}}
.top .wrap{{display:flex;align-items:center;justify-content:space-between;height:60px}}
.marca{{font-family:Poppins,sans-serif;font-weight:800;font-size:21px;letter-spacing:-.01em;color:{BR};text-decoration:none}}
.marca b{{color:{PKD};font-weight:800}}
.top img{{height:52px;width:auto;display:block;margin-left:-9px}}  /* GB 27 dic: logo FARO */
.nav{{display:flex;justify-content:space-between;align-items:center;margin:18px 0 0;font-family:'Space Mono',monospace;font-size:12px;letter-spacing:.04em;color:{MUT}}}
.nav a{{color:{BR};text-decoration:none;font-family:Poppins,sans-serif;font-weight:600;font-size:14px;letter-spacing:0}}
.regla{{height:2px;background:{BR};margin:16px 0 14px}}
.tag{{display:inline-block;font-family:Poppins,sans-serif;font-weight:600;font-size:12px;padding:3px 10px;border-radius:999px;background:#fff;border:1px solid #D9D2CC;color:#1F1A17}}
.ai{{background:#1F1A17;color:#fff;padding:0 3px;border-radius:3px}}
.desc{{font-size:13.5px;color:{MUT};margin:6px 0 0;line-height:1.45}}
.donde{{font-family:'Space Mono',monospace;font-size:12px;letter-spacing:.05em;color:{MUT};text-transform:uppercase;margin-top:22px}}
.cifra{{font-family:Poppins,sans-serif;font-weight:800;font-size:56px;line-height:1;letter-spacing:-.03em;color:{PKD};margin:10px 0 4px;white-space:nowrap}}
.cifra.larga{{font-size:44px}}
.pie{{font-size:14px;color:{MUT}}}
h1{{font-family:Poppins,sans-serif;font-weight:700;font-size:27px;line-height:1.2;letter-spacing:-.01em;color:{BR};margin:16px 0 18px}}
.cuerpo p{{margin:0 0 14px}}
.cuerpo b{{font-family:Poppins,sans-serif;font-weight:600;color:{BR}}}
.graf{{width:100%;height:auto;display:block;border:1px solid #EADFD6;border-radius:12px;margin:6px 0 16px}}
.fuente{{font-size:14px;color:{MUT};margin:4px 0 0}}
.comp{{display:flex;align-items:center;gap:16px;margin:22px 0 0;padding-top:14px;border-top:1px solid #EADFD6}}
.comp span{{font-family:Poppins,sans-serif;font-weight:600;font-size:9px;letter-spacing:.14em;color:#A89A90}}
.comp a{{display:inline-flex;color:#7A6A60;text-decoration:none;font-family:Poppins,sans-serif;font-weight:700;font-size:14px;min-width:24px;min-height:24px;align-items:center;justify-content:center}}
.comp svg{{width:17px;height:17px}}
.sig{{display:block;margin:30px 0 0;padding:18px 20px;background:#fff;border:1px solid #EADFD6;border-radius:16px;text-decoration:none;color:{INK}}}
.sig small{{display:block;font-family:'Space Mono',monospace;font-size:11px;letter-spacing:.05em;color:{MUT};margin-bottom:6px}}
.sig strong{{display:block;font-family:Poppins,sans-serif;font-weight:700;font-size:17px;line-height:1.3;color:{BR}}}
.sig em{{display:block;font-style:normal;font-family:Poppins,sans-serif;font-weight:600;font-size:14px;color:{PKD};margin-top:8px}}
.sus[hidden]{{display:none}}.sus{{margin:28px 0 0;padding:22px 20px;background:{ARE};border-radius:16px}}
.sus strong{{display:block;font-family:Poppins,sans-serif;font-weight:700;font-size:19px;color:{BR}}}
.sus p{{margin:4px 0 14px;font-size:15px;color:{MUT}}}
.btn{{display:flex;align-items:center;justify-content:center;min-height:48px;border-radius:14px;background:{BR};color:#fff;font-family:Poppins,sans-serif;font-weight:600;font-size:15px;text-decoration:none}}
.btn2{{display:flex;align-items:center;justify-content:center;min-height:46px;border-radius:14px;background:#fff;border:1.5px solid {BR};color:{BR};font-family:Poppins,sans-serif;font-weight:600;font-size:14px;text-decoration:none;margin-top:12px}}
footer{{margin:36px 0 0;padding:26px 0 34px;background:{BR};color:#E9C9A8;font-size:13px}}
footer b{{font-family:Poppins,sans-serif;color:#fff}}footer b i{{font-style:normal;color:{PK}}}
footer a{{color:#E9C9A8;text-decoration:none}}.contacto{{margin-top:12px;padding-top:10px;border-top:1px solid rgba(233,201,168,.25);font-size:12.5px;opacity:.85}}
.item{{display:flex;gap:14px;align-items:flex-start;padding:16px 0;border-bottom:1px solid #E6DCD2;text-decoration:none;color:{INK}}}
.item .n{{flex:0 0 118px;white-space:nowrap;font-family:Poppins,sans-serif;font-weight:800;font-size:19px;line-height:1.15;color:{PKD}}}
.item .t{{font-family:Poppins,sans-serif;font-weight:600;font-size:16px;line-height:1.3;color:#2A1200;margin-top:6px}}
.item .f{{color:#B9AAA0;font-size:20px;align-self:center}}
@media (min-width:700px){{body{{font-size:18px}}h1{{font-size:34px}}.cifra{{font-size:72px}}.cifra.larga{{font-size:56px}}.wrap{{padding:0 24px}}.btn,.btn2{{display:inline-flex;padding:0 26px;border-radius:999px}}}}
'''

ICONOS = {
    'li': '<b style="font-size:15px">in</b>',
    'wa': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 11.5a8 8 0 0 1-11.8 7L4 20l1.5-4.2A8 8 0 1 1 20 11.5z"/></svg>',
    'x': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M4 4l16 16M20 4L4 20"/></svg>',
    'mail': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>',
}


def compartir(url, texto):
    u, t = urllib.parse.quote(url, safe=''), urllib.parse.quote(texto, safe='')
    links = [
        ('li', 'LinkedIn', f'https://www.linkedin.com/sharing/share-offsite/?url={u}'),
        ('wa', 'WhatsApp', f'https://wa.me/?text={t}%0A{u}'),
        ('x', 'X', f'https://x.com/intent/post?text={t}&url={u}'),
        ('mail', 'Correo', f'mailto:?subject={t}&body={t}%0A{u}'),
    ]
    a = ''.join(f'<a href="{h}" target="_blank" rel="noopener" aria-label="Compartir en {n}">{ICONOS[k]}</a>' for k, n, h in links)
    return f'<div class="comp"><span>COMPARTIR</span>{a}</div>'


def pagina(titulo, desc, url, og, cuerpo, fecha_txt):
    return f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(titulo)} · FARO TID</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(url)}">
<meta property="og:type" content="article"><meta property="og:site_name" content="FARO TID · TID Academy">
<meta property="og:title" content="{esc(titulo)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(url)}"><meta property="og:image" content="{esc(og)}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="627"><meta property="og:locale" content="es_AR">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(titulo)}"><meta name="twitter:image" content="{esc(og)}">
{FONTS}<style>{CSS}</style></head><body>
<header class="top"><div class="wrap"><a class="marca" href="index.html"><img src="../assets/faro-logo.svg" alt="FARO" height="52"></a></div></header>
<main class="wrap">{cuerpo}
<div class="sus sus-reenviar" hidden><strong>¿Le sirve a alguien de tu equipo?</strong><p>Reenviale esta nota: le llega con su propia tarjeta y, si le gusta, se suscribe gratis.</p><a class="btn" href="https://wa.me/?text={urllib.parse.quote(titulo + chr(10) + url, safe='')}" target="_blank" rel="noopener">Reenviar por WhatsApp</a><a class="btn2" href="mailto:?subject={urllib.parse.quote(titulo, safe='')}&amp;body={urllib.parse.quote(titulo + chr(10) + url, safe='')}">Reenviar por correo</a></div>
<div class="sus sus-nuevo"><strong>FARO llega gratis cada mañana</strong><p>Lo esencial de la IA para quienes transforman organizaciones. A las 6:00, en tu correo.</p><a class="btn" href="{SUSCRIBIR}" target="_blank" rel="noopener">Suscribirme gratis</a></div>
</main>
<footer><div class="wrap"><b>FARO <i>TID</i></b><br>Update diario de IA · TID Academy · The Iron Dog<br>{fecha_txt}<div class="contacto"><a href="mailto:hi@theirondog.ai?subject=Contacto%20desde%20FARO%20TID">hi@theirondog.ai</a> · <a href="https://theirondog.ai" target="_blank" rel="noopener">theirondog.ai</a></div></div></footer>
<script>(function(){{try{{var q=new URLSearchParams(location.search);if(q.get('de')==='mail'){{localStorage.setItem('faro_sus','1');history.replaceState(null,'',location.pathname);}}if(localStorage.getItem('faro_sus')==='1'){{document.querySelector('.sus-nuevo').hidden=true;document.querySelector('.sus-reenviar').hidden=false;}}}}catch(e){{}}}})();</script>
</body></html>'''


def og_html(n, fecha_txt, perro):
    larga = len(n['cifra']) > 9
    return f'''<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>
*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:627px;background:{CRE};font-family:'Libre Franklin';overflow:hidden}}
.c{{position:absolute;inset:0;padding:54px 64px}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.lg{{height:96px;width:auto;margin:-16px 0 -16px -16px}}
.tag{{display:inline-block;font-family:Poppins;font-weight:600;font-size:22px;padding:5px 16px;border-radius:999px;background:#fff;border:2px solid #D9D2CC;color:#1F1A17}}
.ai{{background:#1F1A17;color:#fff;padding:0 5px;border-radius:5px}}
.r{{height:4px;background:{BR};margin:26px 0 30px}}
.f{{font-family:Poppins;font-weight:800;font-size:{150 if not larga else 116}px;line-height:.95;letter-spacing:-.03em;color:{PKD};white-space:nowrap}}
.t{{font-family:Poppins;font-weight:700;font-size:48px;line-height:1.15;color:{BR};margin-top:22px;max-width:1000px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.b{{position:absolute;left:64px;right:64px;bottom:40px;display:flex;justify-content:space-between;align-items:flex-end;font-family:'Space Mono';font-size:20px;color:{MUT};letter-spacing:.04em}}
.b img{{height:74px;mix-blend-mode:multiply}}
</style></head><body><div class="c"><div class="top"><img class="lg" src="{os.path.join(ROOT, 'assets', 'faro-logo.svg')}" alt="FARO">{tag(n['bloque'])}</div><div class="r"></div>
<div class="f">{esc(n['cifra'])}</div><div class="t">{esc(n['corto'])}</div></div>
<div class="b"><span>{fecha_txt.upper()} · TID ACADEMY</span></div></body></html>'''


def main():
    cfg = json.load(open(sys.argv[1]))
    base = cfg.get('base', 'https://faro.theirondog.ai/notas')
    if '--base' in sys.argv:
        base = sys.argv[sys.argv.index('--base') + 1]
    fecha = cfg['fecha']
    y, mth, d = map(int, fecha.split('-'))
    import datetime
    dia = DIAS[datetime.date(y, mth, d).weekday()]
    fecha_txt = f'{dia.capitalize()} {d} {MESES[mth-1]} {y} · N.º {cfg["numero"]}'
    out = os.path.join(ROOT, fecha)
    os.makedirs(os.path.join(out, 'og'), exist_ok=True)
    soup = BeautifulSoup(open(cfg['edicion'], encoding='utf-8').read(), 'html.parser')
    edir = os.path.dirname(cfg['edicion'])
    notas = cfg['notas']
    for n in notas:
        n.update(parse_nota(soup, n['id'], edir, os.path.join(out, 'img')))
    url_dia = f'{base}/{fecha}/'
    og_jobs = []
    for i, n in enumerate(notas):
        url = f'{url_dia}{n["slug"]}.html'
        og = f'{url_dia}og/{n["slug"]}.png'
        num, nombre, descb = BLOQUES[n['bloque']]
        larga = ' larga' if len(n['cifra']) > 9 else ''
        cuerpo = [f'<div class="nav"><a href="index.html">← Las 5 de hoy</a><span>{i+1} / {len(notas)}</span></div><div class="regla"></div>',
                  f'<div>{tag(n["bloque"])}</div><p class="desc">{descb}</p>',
                  f'<div class="donde">{esc(n["org"] or n["eyebrow"])}</div>',
                  f'<div class="cifra{larga}">{esc(n["cifra"])}</div><div class="pie">{esc(n["cifra_pie"])}</div>',
                  f'<h1>{esc(n["titulo"])}</h1>']
        if n['img']:
            cuerpo.append(f'<img class="graf" src="{n["img"]}" alt="{esc(n["imgalt"])}">')
        cuerpo.append('<div class="cuerpo">' + ''.join(f'<p>{p}</p>' for p in n['paras']) + '</div>')
        cuerpo.append(f'<p class="fuente">Fuente: {n["fuente"]}</p>')
        cuerpo.append(compartir(url, n['corto']))
        if i + 1 < len(notas):
            s = notas[i + 1]
            cuerpo.append(f'<a class="sig" href="{s["slug"]}.html"><small>SIGUIENTE · {i+2} / {len(notas)}</small><strong>{esc(s["corto"])}</strong><em>Leer →</em></a>')
        else:
            cuerpo.append('<a class="sig" href="index.html"><small>LISTO</small><strong>Leíste las 5 de hoy</strong><em>Volver a las 5 →</em></a>')
        cuerpo.append(f'<a class="btn2" href="{cfg["edicion_web"]}" target="_blank" rel="noopener">Ver la edición completa del día</a>')
        desc = plain(n['paras'][0])[:180] if n['paras'] else n['cifra_pie']
        open(os.path.join(out, n['slug'] + '.html'), 'w').write(pagina(n['titulo'], desc, url, og, ''.join(cuerpo), fecha_txt))
        oh = os.path.join(out, 'og', n['slug'] + '.og.html')
        open(oh, 'w').write(og_html(n, fecha_txt, os.path.join(ROOT, "assets", "perro.gif")))
        og_jobs.append([oh, os.path.join(out, 'og', n['slug'] + '.png')])
    # índice del día
    items = ''.join(f'<a class="item" href="{n["slug"]}.html"><div class="n">{esc(n["cifra"])}</div><div style="flex:1">{tag(n["bloque"])}<div class="t">{esc(n["corto"])}</div></div><div class="f">›</div></a>' for n in notas)
    idx = (f'<div class="nav"><span>{fecha_txt.upper()}</span></div><div class="regla"></div><h1 style="margin:0 0 4px">Las 5 de hoy</h1>'
           f'<p class="desc" style="margin:0 0 6px">Lo esencial de la IA del día, en una pantalla. Tocá una para leerla.</p>{items}'
           f'<a class="btn2" href="{cfg["edicion_web"]}" target="_blank" rel="noopener">Ver la edición completa del día</a>')
    open(os.path.join(out, 'index.html'), 'w').write(pagina('Las 5 de hoy · ' + fecha_txt, 'Lo esencial de la IA del día en cinco notas.', url_dia, f'{url_dia}og/{notas[0]["slug"]}.png', idx, fecha_txt))
    json.dump(og_jobs, open(os.path.join(out, 'og', 'jobs.json'), 'w'))
    print('ok', out, len(notas), 'notas')


if __name__ == '__main__':
    main()
