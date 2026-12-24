#!/usr/bin/env python3
"""FARO · páginas por nota, corrida AUTOMÁTICA de cada noche (sin intervención de GB ni del hilo de diseño).

Uso (desde cualquier clon del repo, rama de Pages claude/project-thread-yxlvcg):
    python3 notas/_gen/auto.py AAAA-MM-DD [--push]

1. Arma notas/_gen/config-AAAA-MM-DD.json con las 5 esenciales de ediciones/AAAA-MM-DD/spec-diseno.json
   (cifra, pie y título corto en ES) y el bloque de cada nota según beehiiv/uat/AAAA-MM-DD/spec.json.
   Slug = título corto sin palabras vacías, máx. 6 palabras. Si ya existe un config del día, lo respeta.
2. Corre gen_notas.py y og.js (tarjetas 1200×627).
3. Copia el config a /mnt/project-files/faro-tid/diseno-pro/pagina-por-nota/ (lo lee gen_mail_dia.py para los «Leer»).
4. Con --push: commit y push a la rama de Pages (antes fetch + merge; el CNAME de la raíz no se toca).
Después: comprobar que https://faro.theirondog.ai/notas/AAAA-MM-DD/ responde 200 (Claude_Browser o el UAT de links).
"""
import sys, os, json, re, subprocess, unicodedata, shutil
F = sys.argv[1]
G = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(G))
PF = '/mnt/project-files/faro-tid/'
ED = os.environ.get('FARO_ED', PF + 'ediciones/') + F + '/'
SD = json.load(open(ED + 'spec-diseno.json'))
BSP = json.load(open(os.environ.get('FARO_UAT', PF + 'beehiiv/uat/') + F + '/spec.json'))
run = lambda *c, **k: subprocess.run(c, check=True, **k)

VACIAS = set('a al ante con contra de del desde el en entre es la las lo los para por que se sin su sus un una y ya o u como cuando mas más ha han hay le les no sobre tras'.split())
def slug(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    w = [x for x in re.split(r'[^a-z0-9]+', t) if x and x not in VACIAS]
    return '-'.join(w[:6])
bl = {}
for k, b in (('corp', 'c'), ('hum', 'h'), ('tema', 'm'), ('voc', 'v')):
    for x in BSP.get(k, []): bl[x[0] if isinstance(x, list) else x] = b
cfgp = f'{G}/config-{F}.json'
if not os.path.exists(cfgp):
    notas, usados = [], set()
    for i in SD['esenciales']:
        s = slug(SD['corto'][i]['es']) or i
        if s in usados: s += '-' + i
        usados.add(s)
        notas.append(dict(id=i, slug=s, bloque=bl.get(i, 'c'), cifra=SD['cifras'].get(i, {}).get('es', '').replace('%', ' %').replace('  %', ' %'),
                          cifra_pie=SD['cifra_pie'].get(i, {}).get('es', ''), corto=SD['corto'][i]['es']))
    json.dump(dict(fecha=F, numero=SD.get('numero', ''), edicion=ED + 'faro-tid.html',
                   edicion_web=f'https://faro-tid.beehiiv.com/p/faro-tid-{F}', notas=notas), open(cfgp, 'w'), ensure_ascii=False, indent=1)
run('python3', 'gen_notas.py', f'config-{F}.json', cwd=G)
run('node', 'og.js', f'../{F}/og/jobs.json', cwd=G)
os.makedirs(PF + 'diseno-pro/pagina-por-nota/', exist_ok=True)
shutil.copy(cfgp, PF + 'diseno-pro/pagina-por-nota/')
if '--push' in sys.argv:
    br = 'claude/project-thread-yxlvcg'
    run('git', 'fetch', '-q', 'origin', br, cwd=REPO); run('git', 'merge', '-q', '--no-edit', 'FETCH_HEAD', cwd=REPO)
    assert os.path.exists(REPO + '/CNAME'), 'falta CNAME: no pushear'
    run('git', 'add', f'notas/{F}', f'notas/_gen/config-{F}.json', cwd=REPO)
    if subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=REPO).returncode:
        run('git', 'commit', '-q', '-m', f'notas: páginas por nota {F} (automático)', cwd=REPO)
        for t in range(4):
            if subprocess.run(['git', 'push', '-q', 'origin', f'HEAD:{br}'], cwd=REPO).returncode == 0: break
        else: sys.exit('push falló')
print('ok', F, [n['slug'] for n in json.load(open(cfgp))['notas']])
