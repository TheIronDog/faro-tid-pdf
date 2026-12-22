# FARO · página propia por nota (piloto «Las 5 de hoy», ES)

Cada noche, después de cerrar la edición:

    cd notas/_gen
    python3 gen_notas.py config-AAAA-MM-DD.json      # páginas + índice + plantillas OG
    node og.js ../AAAA-MM-DD/og/jobs.json            # tarjetas para compartir 1200×627

Config: fecha, número, ruta de la edición archivada (faro-tid.html del día), link a la edición web en beehiiv y las 5 notas (id, slug, bloque c/h/m/v, cifra, pie de cifra, título corto = el de «Las 5 de hoy»).
El texto, la fuente y el gráfico salen de la edición archivada: no se reescribe nada.
Salida: notas/AAAA-MM-DD/{index.html, <slug>.html, og/<slug>.png, img/}.
Dirección pública: https://faro.theirondog.ai/notas/AAAA-MM-DD/<slug>.html (subdominio propio, CNAME faro → theirondog.github.io en GoDaddy, 21 dic). Los links viejos de theirondog.github.io/faro-tid-pdf/ redirigen solos.
En el mail, «Leer la nota» y cada ítem de «Las 5 de hoy» apuntarían a estas páginas.
Suscriptor vs. visitante: los links del mail llevan ?de=mail; la página lo recuerda (localStorage), limpia la dirección y cambia «Suscribirme» por «Reenviá esta nota». Lo compartido va siempre sin marca.

## Automático (desde el 23 dic 2026)
La corrida de cada noche (hilo beehiiv, runbook paso 00q) ejecuta, después de escribir uat/AAAA-MM-DD/spec.json:

    python3 notas/_gen/auto.py AAAA-MM-DD --push

Arma el config solo (5 esenciales de spec-diseno.json, slug desde el título corto), genera páginas y tarjetas OG,
copia el config a /mnt/project-files/faro-tid/diseno-pro/pagina-por-nota/ y pushea a la rama de Pages.
Correrlo ANTES de gen_mail_dia.py, así los «Leer» del mail apuntan a estas páginas.
