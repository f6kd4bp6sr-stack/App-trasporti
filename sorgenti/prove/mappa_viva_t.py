import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""La mappa da sola (27/12/2026): solo mappa.js in una pagina vuota, con le strade vere del nostro sito. Si controlla che i mezzi stiano su una tela
loro (una posizione nuova non fa ridisegnare la città), che scivolino da una posizione vera all'altra e poi tutto si fermi; che un pezzo di mappa
che non arriva non venga richiesto di continuo; che le scritte non finiscano sotto quello che la pagina mette sopra la mappa; che il punto cercato
finisca nella parte che si vede; che da lontano i mezzi delle altre linee restino come puntini; che su iPad le vie ci siano come sul telefono;
che trascinarla resti fluido anche dove ridisegnarla costa."""
import json
QUI_ = (45.0711, 7.6857)
BASE_ = """([w, h, r, opz]) => { document.body.innerHTML = ''; document.body.style.cssText = 'margin:0;color:#111;background:#fff'; const c = document.createElement('div'); c.id = 'campo'; c.style.cssText = `position:relative;width:${w}px;height:${h}px`; document.body.append(c);
  window.testi = []; const v = CanvasRenderingContext2D.prototype, f = v.fillText; if (!v.vera) { v.vera = f; v.fillText = function (t, x, y) { const m = this.getTransform(), k = m.a ? Math.hypot(m.a, m.b) : 1, d = this.canvas.width / Math.max(1, this.canvas.getBoundingClientRect().width); testi.push([String(t), (m.a * x + m.c * y + m.e) / d, (m.b * x + m.d * y + m.f) / d, this.canvas.className]); return v.vera.call(this, t, x, y); }; }
  window.eventi = []; const m = window.m = FM_MAPPA.crea(Object.assign({ base: '/muoviti/mappa/', tocco: x => eventi.push(['tocco', x]), ko: () => eventi.push(['ko']) }, opz || {}, window.OPZ ? window.OPZ(c) : {})); m.el.style.height = h + 'px'; c.append(m.el); m.vista(45.0711, 7.6857, r); return true; }"""
PRONTA = "() => { const s = m.stato(); return s.pronta && s.servono.length > 0 && s.servono.every(k => s.riquadri.includes(k)); }"
CARICATA = "() => { const s = m.stato(); return s.pronta && (s.citta || (s.servono.length > 0 && s.servono.every(k => s.riquadri.includes(k)))); }"
# il colore della tela dei mezzi in un punto della mappa (opacità): 0 = lì non è disegnato niente
TINTA = "([x, y]) => { const c = document.querySelector('.fm-mappa-m'); if (!c) return -1; const k = c.width / c.getBoundingClientRect().width; let n = 0; const d = c.getContext('2d').getImageData(Math.round((x - 3) * k), Math.round((y - 3) * k), Math.round(6 * k), Math.round(6 * k)).data; for (let i = 3; i < d.length; i += 4) if (d[i] > 90) n++; return n / (d.length / 4); }"
DOVE = "([la, lo]) => { const s = m.stato(), z = m.metri ? m.metri([la, lo]) : null; return z && [s.w / 2 + (z[0] - s.x) * s.s, s.h / 2 - (z[1] - s.y) * s.s]; }"
async def pagina(b, w=402, h=580, r=400, opz=None, prima=None, **k):
    c = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, **k); p = await c.new_page(); p.err = []; p.on('pageerror', lambda e: p.err.append(str(e)))
    p.chieste = []; p.on('request', lambda q: p.chieste.append(q.url.split('/mappa/')[1].split('?')[0]) if '/mappa/' in q.url else None)
    await p.goto('http://localhost:8766/muoviti/version.json'); await p.add_script_tag(url='/muoviti/mappa.js')
    if prima: await p.evaluate('() => { ' + prima + ' }')
    p.blocca = None
    async def file(route):
        if p.blocca and re.search(p.blocca, route.request.url): return await route.abort()
        await route.continue_()
    await p.route('**/muoviti/mappa/**', file); return p
async def apre(p, w=402, h=580, r=400, opz=None): await p.evaluate(BASE_, [w, h, r, opz])
M1 = "[{id:'/4/1',testo:'4',lat:45.0711,lon:7.6857,dir:90,vivo:true,mia:true},{id:'/99/2',testo:'99',lat:45.0722,lon:7.6870,dir:null,vivo:true,mia:false}]"
async def mezzi(b):
    p = await pagina(b); await apre(p); await p.wait_for_function(PRONTA, timeout=15000); await p.wait_for_timeout(300)
    await p.evaluate("m.mezzi(" + M1 + ")"); await p.wait_for_timeout(250); s = await p.evaluate("m.stato()"); g = s['mezzi'][0]; d0 = s['disegni']
    atteso(s['ultimo']['mezzi'] == 2 and await p.evaluate(TINTA, [g['x'], g['y']]) > .8, f"i mezzi si disegnano su una tela loro, sopra la mappa ({s['ultimo']['mezzi']})")
    # venti posizioni nuove di fila: la città sotto non si ridisegna mai
    for i in range(20): await p.evaluate("i => m.mezzi([{id:'/4/1',testo:'4',lat:45.0711+i*.00001,lon:7.6857,dir:90,vivo:true,mia:true}])", i); await p.wait_for_timeout(20)
    await p.wait_for_timeout(1300); s = await p.evaluate("m.stato()"); atteso(s['disegni'] == d0 and s['mezzi'][0]['id'] == '/4/1', f"venti posizioni nuove: la mappa sotto non si ridisegna ({s['disegni'] - d0} volte), si muovono solo i mezzi")
    # si sposta di circa 130 metri: scivola (a metà strada né di qua né di là), poi è arrivato, e allora non si disegna più niente
    a = s['mezzi'][0]; await p.evaluate("m.mezzi([{id:'/4/1',testo:'4',lat:45.0711+.0012,lon:7.6857,dir:0,vivo:true,mia:true}])"); z = (await p.evaluate("m.stato()"))['mezzi'][0]
    meta = await p.evaluate("""([a, z, T]) => new Promise(ok => { const t = eval(T), out = [], da = performance.now(); (function giro() { const ms = performance.now() - da; out.push([Math.round(ms), ...[0, .25, .5, .75, 1].map(k => +t([a.x, a.y + (z.y - a.y) * k]).toFixed(1))]); if (ms < 1500) setTimeout(giro, 60); else ok(out); })(); })""", [a, z, '(' + TINTA + ')'])
    mezzo = [r for r in meta if max(r[2:5]) > .8 and r[1] < .5 and r[5] < .5]; fine = meta[-1]
    atteso(len(mezzo) >= 2 and fine[5] > .8 and max(fine[1:4]) == 0, f"spostandosi scivola da una posizione vera all'altra in un secondo e poi sta dove deve ({len(mezzo)} momenti a metà strada, alla fine {fine})")
    n0 = (await p.evaluate("m.stato()")).get('disegniMezzi'); await p.wait_for_timeout(700); n1 = (await p.evaluate("m.stato()")).get('disegniMezzi'); atteso(n0 is not None and n0 == n1, f'fermi i mezzi si ferma anche il disegno: niente lavoro inutile ({n0}, {n1})')
    # un salto di tre chilometri non è un viaggio: compare di là, senza attraversare la città
    await p.evaluate("m.mezzi([{id:'/4/1',testo:'4',lat:45.0711,lon:7.6857,dir:0,vivo:true,mia:true}])"); await p.wait_for_timeout(1200); await p.evaluate("m.mezzi([{id:'/4/1',testo:'4',lat:45.0981,lon:7.6857,dir:0,vivo:true,mia:true}])"); await p.wait_for_timeout(120)
    d = await p.evaluate("(() => { const c = document.querySelector('.fm-mappa-m'); if (!c) return -1; const q = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < q.length; i += 4) if (q[i]) n++; return n; })()"); atteso(d == 0, f'un salto di tre chilometri non si anima ({d})')
    atteso(not p.err, f'nessun errore ({p.err[:2]})'); await p.context.close()
async def fermo(b):
    p = await pagina(b, reduced_motion='reduce'); await apre(p); await p.wait_for_function(PRONTA, timeout=15000); await p.evaluate("m.mezzi(" + M1 + ")"); await p.wait_for_timeout(200)
    a = (await p.evaluate("m.stato()"))['mezzi'][0]; await p.evaluate("m.mezzi([{id:'/4/1',testo:'4',lat:45.0711+.0012,lon:7.6857,dir:0,vivo:true,mia:true}])"); await p.wait_for_timeout(90); z = (await p.evaluate("m.stato()"))['mezzi'][0]
    atteso(await p.evaluate(TINTA, [z['x'], z['y']]) > .8 and await p.evaluate(TINTA, [a['x'], a['y']]) == 0, 'con «Riduci movimento» il mezzo passa subito alla posizione nuova'); await p.context.close()
async def rete(b):
    # i pezzi di mappa non arrivano: ognuno si chiede una volta, non sessanta al secondo; torna la rete e arrivano subito
    p = await pagina(b); p.blocca = r'/(-?\d+_-?\d+|citta)\.json'; await apre(p); await p.wait_for_function("() => m.stato().pronta", timeout=8000); await p.wait_for_timeout(1500); v = [x for x in p.chieste if x != 'indice.json']; s = await p.evaluate("m.stato()")
    atteso(0 < len(v) <= 6 and s['errore'], f"senza rete un pezzo di mappa si chiede una volta sola, poi si aspetta ({len(v)} richieste in un secondo e mezzo; scritta: {s['errore']!r})")
    for _ in range(9): await p.evaluate("document.querySelector('[data-mz=\"-\"]').click()"); await p.wait_for_timeout(60)
    await p.wait_for_timeout(900); n = p.chieste.count('citta.json'); atteso(1 <= n <= 2, f'lo stesso per la vista da lontano ({n} richieste)')
    p.blocca = None; await p.evaluate("dispatchEvent(new Event('online'))"); ok = True
    try: await p.wait_for_function(CARICATA, timeout=4000)
    except Exception: ok = False
    s = await p.evaluate("m.stato()"); atteso(ok and not s['errore'], f"torna la rete: i pezzi che mancavano si richiedono subito e la scritta va via ({s['errore']!r})"); await p.context.close()
async def coperti(b):
    # la pagina mette dei tasti sopra la mappa: sotto non si scrive niente, e il centro è quello della parte che si vede
    p = await pagina(b, prima="window.OPZ = c => { const s = document.createElement('div'); s.id = 'sopra'; s.style.cssText = 'position:absolute;left:0;top:0;width:300px;height:90px;z-index:2'; c.append(s); return { copre: () => [s], qui: () => eventi.push(['qui']), fonti: 'Fermate: GTT' }; }")
    await apre(p); await p.wait_for_function(PRONTA, timeout=15000); await p.wait_for_timeout(500); await p.evaluate("testi.length = 0; m.ridisegna()"); await p.wait_for_timeout(300)
    sotto = await p.evaluate("testi.filter(t => t[1] < 300 && t[2] < 90).map(t => t[0])"); tutti = await p.evaluate("testi.length"); atteso(tutti > 8 and not sotto, f'sotto quello che sta sopra la mappa non si scrive ({tutti} scritte, coperte: {sotto[:4]})')
    atteso(await p.evaluate("typeof m.margini === 'function' && typeof m.mostra === 'function' && typeof m.inquadra === 'function'"), 'la mappa sa quanta parte è coperta e porta un punto in vista')
    if await p.evaluate("typeof m.margini === 'function'"):
        await p.evaluate("m.margini({ su: 90, giu: 300 }); document.querySelector('[data-mz=c]').click()"); await p.wait_for_timeout(150); d = await p.evaluate(DOVE, list(QUI_))
        atteso(d and abs(d[0] - 201) < 3 and abs(d[1] - (90 + 280) / 2) < 3 and await p.evaluate("eventi.some(e => e[0] === 'qui')"), f'◎ riporta me al centro della parte che si vede e lo dice alla pagina ({d})')
        s0 = await p.evaluate("m.stato()"); await p.evaluate("m.mostra(45.0712, 7.6858)"); s1 = await p.evaluate("m.stato()"); atteso([s0['x'], s0['y'], s0['s']] == [s1['x'], s1['y'], s1['s']], 'un punto che si vede già non fa muovere la mappa')
        await p.evaluate("m.mostra(45.0640, 7.6857)"); d = await p.evaluate(DOVE, [45.0640, 7.6857]); s1 = await p.evaluate("m.stato()"); atteso(d and 90 < d[1] < 280 and 0 < d[0] < 402 and s1['s'] == s0['s'] and await p.evaluate("m.spostata()"), f'un punto coperto o fuori viene portato nella parte libera, alla stessa distanza ({d})')
        await p.evaluate("m.inquadra([[45.0711, 7.6857], [45.0600, 7.6700], [45.0800, 7.7000]])"); D = [await p.evaluate(DOVE, x) for x in ([45.0711, 7.6857], [45.0600, 7.6700], [45.0800, 7.7000])]; atteso(all(90 < d[1] < 280 and 0 < d[0] < 402 for d in D), f'più punti insieme: ci stanno tutti nella parte libera ({D})')
    f = await p.inner_text('.fm-mappa-f'); atteso('OpenStreetMap' in f and 'Fermate: GTT' in f, f'la riga delle fonti dice anche quelle della pagina ({f!r})')
    t = await p.evaluate("[...document.querySelectorAll('.fm-mappa-t button')].map(b => { const r = b.getBoundingClientRect(); return [r.width, r.height]; })"); atteso(all(min(x) >= 44 for x in t), f'i tasti della mappa sono grandi abbastanza per un dito ({t})'); atteso(not p.err, f'nessun errore ({p.err[:2]})'); await p.context.close()
async def lontano(b):
    p = await pagina(b); await apre(p); await p.wait_for_function(PRONTA, timeout=15000); await p.evaluate("m.mezzi(" + M1 + ".concat([...Array(30)].map((_, i) => ({ id: '/50/' + i, testo: '50', lat: 45.055 + i * .001, lon: 7.67 + i * .001, dir: 0, vivo: true, mia: false }))))")
    for _ in range(3): await p.evaluate("document.querySelector('[data-mz=\"-\"]').click()"); await p.wait_for_timeout(80)
    await p.wait_for_timeout(400); s = await p.evaluate("m.stato()"); u = s['ultimo']; atteso(s['s'] < .2 and u['mezzi'] == 1 and (u.get('puntini') or 0) >= 25, f"da lontano le targhette sono solo delle linee di qui, gli altri mezzi restano come puntini ({s['s']:.2f}, {u['mezzi']} targhette, {u.get('puntini')} puntini)"); await p.context.close()
async def ipad(b):
    p = await pagina(b, 1032, 1376); await apre(p, 1032, 1376, 3400); await p.wait_for_function(CARICATA, timeout=20000); s = await p.evaluate("m.stato()"); atteso(.14 < s['s'] < .17 and not s['ultimo']['lontano'] and len(s['servono']) > 16, f"su iPad, a parità di distanza, ci sono le vie e non solo la città da lontano ({s['s']:.2f}, {len(s['servono'])} riquadri)"); await p.context.close()
# un gesto (un dito che trascina per 40 passi, poi due dita che si allargano per 30) con l'orologio dei fotogrammi in mano alla prova: quello che viene dopo un
# disegno intero arriva dopo «costo» millesimi, gli altri dopo 16. A ogni fotogramma: quanti disegni, dov'è la fermata, e come è spostata la tela
GESTO = """([costo, passo]) => new Promise(ok => { const el = m.el, cv = el.querySelector('canvas'), vero = window._raf || (window._raf = requestAnimationFrame.bind(window)), out = []; let tempo = window._ora || performance.now(), ultimo = -1, letta = -2, pieno = false, i = 0; const n = () => m.stato().disegni;
  const foto = () => { const s = m.stato(), a = el.getBoundingClientRect(), b = cv.getBoundingClientRect(); if (letta === ultimo) out.pop(); letta = ultimo; out.push([s.disegni, s.segni[0].x, s.segni[0].y, b.left - a.left, b.top - a.top, b.width / a.width]); }; /* una per fotogramma, l'ultima: quella che si vede */
  window.requestAnimationFrame = f => vero(t => { if (t !== ultimo) { ultimo = t; window._ora = tempo += pieno ? costo : passo; pieno = false; } const q = n(); f(tempo); if (n() !== q) pieno = true; foto(); });
  const R = el.getBoundingClientRect(), va = (tipo, id, x, y) => cv.dispatchEvent(new PointerEvent(tipo, { pointerId: id, clientX: R.left + x, clientY: R.top + y, bubbles: true })); foto(); const n0 = n(); let n1 = 0;
  va('pointerdown', 7, 200, 300); (function giro() { i++; if (i <= 40) va('pointermove', 7, 200 + i * 3, 300 - i * 2); else if (i === 41) { va('pointermove', 7, 230, 250); va('pointerdown', 8, 170, 250); } else if (i <= 71) { va('pointermove', 7, 230 + (i - 41) * 2, 250); va('pointermove', 8, 170 - (i - 41) * 2, 250); }
    else if (i === 72) { n1 = n(); va('pointerup', 7, 290, 250); va('pointerup', 8, 110, 250); } else if (i > 80) { window.requestAnimationFrame = vero; const s = m.stato(); ok({ out, durante: n1 - n0, fine: out[out.length - 1], dopo: s.disegni - n1, vista: [s.x, s.y, s.s] }); return; } vero(giro); })(); })"""
async def lenta(b):
    p = await pagina(b); await apre(p); await p.wait_for_function(PRONTA, timeout=15000); await p.evaluate("m.segni([{ id: '1', testo: '1', lat: 45.0716, lon: 7.6861 }], [45.0711, 7.6857])"); await p.wait_for_timeout(400); G = {}
    for nome, *tempi in (('svelto', 16, 16), ('risparmio', 33, 33), ('lento', 60, 16), ('lentissimo', 300, 16)): # quanto dura un fotogramma col disegno intero, e uno senza
        await p.evaluate("document.querySelector('[data-mz=c]').click()"); await p.wait_for_timeout(300); G[nome] = g = await p.evaluate(GESTO, tempi); base = {}; g['errore'] = 0; g['spostati'] = 0
        for n, x, y, tx, ty, k in g['out']:
            if n not in base: base[n] = (x, y); g['errore'] = max(g['errore'], abs(tx), abs(ty), abs(k - 1) * 100); continue
            g['spostati'] += abs(tx) + abs(ty) + abs(k - 1) * 100 > .01; g['errore'] = max(g['errore'], abs(k * base[n][0] + tx - x), abs(k * base[n][1] + ty - y))
    a, r, l, ll = G['svelto'], G['risparmio'], G['lento'], G['lentissimo']; fermo = lambda g, m: g['fine'][3:] == [0, 0, 1] and g['dopo'] >= m
    atteso(a['durante'] >= 60 and a['spostati'] == 0, f"dove il telefono ce la fa la mappa si ridisegna a ogni fotogramma, come prima ({a['durante']} disegni, {a['spostati']} spostamenti)")
    atteso(r['durante'] >= 60 and r['spostati'] == 0, f"col risparmio energetico (trenta fotogrammi al secondo per tutti) la si ridisegna sempre lo stesso ({r['durante']} disegni, {r['spostati']} spostamenti)")
    atteso(3 <= l['durante'] <= 14 and l['spostati'] >= 40 and 3 <= ll['durante'] <= 7, f"dove ridisegnarla costa troppo, col dito giù si sposta il disegno già fatto e la si rifà ogni tanto ({l['durante']} e {ll['durante']} disegni, {l['spostati']} spostamenti)")
    atteso(l['errore'] < .6 and ll['errore'] < .6 and l['spostati'], f"il disegno spostato o ingrandito sta sempre al punto giusto (al più {max(l['errore'], ll['errore']):.2f} punti di differenza)")
    atteso(all(max(abs(x - y) for x, y in zip(a['vista'], g['vista'])) < 1e-6 for g in (l, ll)), f"il gesto porta allo stesso posto, comunque la si disegni ({a['vista']}, {l['vista']}, {ll['vista']})")
    atteso(fermo(l, 1) and fermo(ll, 1) and fermo(a, 0), f"alzato il dito la mappa è ridisegnata per intero, nitida ({l['fine'][3:]}, {l['dopo']} disegni dopo)"); atteso(not p.err, f'nessun errore ({p.err[:2]})'); await p.context.close()
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for f, e in zip(('mezzi', 'fermo', 'rete', 'coperti', 'lontano', 'ipad', 'lenta'), await asyncio.gather(mezzi(b), fermo(b), rete(b), coperti(b), lontano(b), ipad(b), lenta(b), return_exceptions=True)):
            if e: atteso(False, f'{f}: la prova si è fermata: {str(e)[:260]}')
        await b.close()
    print('falliti', len(FALLITI)); sys.exit(1 if FALLITI else 0)
asyncio.run(main())
