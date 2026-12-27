import os
_Q = os.path.dirname(os.path.abspath(__file__))
for _f in ('base.py', 'mezzi_finti.py'): exec(open(os.path.join(_Q, _f), encoding='utf-8').read())
"""«Cerca» a tutta mappa (27/12/2026, chiesto da Marco), uguale nell'app di Marco e in quelle personali: la mappa riempie la pagina dalla testata alla
barra, la casella di ricerca sta nella testata, le fermate stanno in un foglio che sale da sotto. Si prova sui telefoni e sugli iPad di famiglia con i
loro bordi veri; poi foglio, tocco su una fermata, ricerca, preferite, mappa spenta, senza posizione, collegamento dei mezzi, orari, primo avvio."""
SCHERMI = {'16 Pro': (402, 874, 62, 34), 'iPhone 14': (390, 844, 47, 34), 'telefono e': (393, 852, 59, 34), 'iPad 11': (834, 1210, 24, 20), 'iPad 13': (1032, 1376, 24, 20)}
DI_LATO = {'16 Pro girato': (874, 402, 0, 21, 62), 'iPhone 14 girato': (844, 390, 0, 21, 47)} # col telefono girato i bordi di sicurezza sono ai lati
async def schermo(P, nome):
    w, h, su, giu, *lato = SCHERMI.get(nome) or DI_LATO[nome]; lato = (lato or [0])[0]; await P.set_viewport_size({'width': w, 'height': h})
    await (await cdp(P)).send('Emulation.setSafeAreaInsetsOverride', {'insets': {'top': su, 'topMax': su, 'bottom': giu, 'bottomMax': giu, 'left': lato, 'leftMax': lato, 'right': lato, 'rightMax': lato}}); await P.wait_for_timeout(450)
# tutto quello che serve sapere della pagina, in una lettura sola (rettangoli: x, y, larghezza, altezza, fondo, destra; si = si vede)
VEDI = """dove => { const R = document.querySelector(dove) || document.body, V = e => { if (!e) return null; const r = e.getBoundingClientRect(), s = getComputedStyle(e); return { x: r.left, y: r.top, w: r.width, h: r.height, b: r.bottom, d: r.right, si: r.width > 2 && r.height > 2 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > .05 }; };
  const q = document.querySelector('header #vcQ'), t = document.querySelector('header h1'), c = R.querySelector('.vc-campo'), m = R.querySelector('.fm-mappa'), corpo = R.querySelector('.vc-corpo'), S = m && m._mappa ? m._mappa.stato() : null, qui = e => { const r = e.getBoundingClientRect(), p = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!p && (p === e || e.contains(p) || p.contains(e)); };
  const carte = [...R.querySelectorAll('.vc-card')], v = R.querySelector('.vc-vivo');
  return { W: innerWidth, H: innerHeight, mappa: V(m), campo: V(c), barra: V(document.querySelector('#fmTab,nav')), q: V(q), qfont: q ? parseFloat(getComputedStyle(q).fontSize) : 0, qsu: !!q && qui(q), qval: q ? q.value : null, titolo: V(t), nome: t ? t.textContent : '', nascosto: t ? getComputedStyle(t).display === 'none' || getComputedStyle(t).visibility === 'hidden' : true,
    menu: V(document.querySelector('#mvMenuBtn,#menuBtn')), linguette: V([...document.querySelectorAll('.pgt')].find(x => x.offsetHeight)), foglio: c ? c.dataset.foglio : null, striscia: V(R.querySelector('.vc-striscia')), strisciaT: R.querySelector('.vc-striscia') ? R.querySelector('.vc-striscia').innerText.replace(/\\s+/g, ' ').trim() : '', aperto: R.querySelector('.vc-striscia [aria-expanded]') ? R.querySelector('.vc-striscia [aria-expanded]').getAttribute('aria-expanded') : null,
    corpo: V(corpo), scorso: corpo ? corpo.scrollTop : 0, vivo: v ? v.innerText.replace(/\\s+/g, ' ').trim() : '', vivoVO: v ? v.getAttribute('aria-label') || v.innerText : '', sopra: V(R.querySelector('.vc-sopra')), sopraT: R.querySelector('.vc-sopra') ? R.querySelector('.vc-sopra').innerText : '', tastiMappa: V(R.querySelector('.fm-mappa-t')), fonti: V(R.querySelector('.fm-mappa-f')), fontiT: R.querySelector('.fm-mappa-f') ? R.querySelector('.fm-mappa-f').textContent : '',
    tasti: [...R.querySelectorAll('.vc-sopra button, .vc-striscia button, .fm-mappa-t button'), ...document.querySelectorAll('header .vc-q button')].filter(b => b.offsetHeight).map(b => { const r = b.getBoundingClientRect(); return [b.getAttribute('aria-label') || b.innerText.trim(), Math.round(r.width), Math.round(r.height)]; }), giu: document.documentElement.scrollHeight - innerHeight, lato: document.documentElement.scrollWidth - innerWidth, scr: Math.round(scrollY),
    carte: carte.map(x => { const r = x.getBoundingClientRect(); return { cod: x.dataset.cod, sel: x.classList.contains('sel'), y: r.top, b: r.bottom, h: r.height }; }), segni: S ? S.segni : [], s: S ? S.s : 0, mx: S ? S.x : 0, my: S ? S.y : 0, io: S ? S.io : null, attivo: document.activeElement ? document.activeElement.id : '' }; }"""
ALTRA = """dove => { const m = document.querySelector(dove + ' .fm-mappa'), S = m._mappa.stato(), R = m.getBoundingClientRect(), giu = document.querySelector(dove + ' .vc-striscia').getBoundingClientRect().top - R.top - 24, gia = new Set(S.segni.map(g => String(g.id))), qui = S.altre.filter(g => g.x > 20 && g.x < 330 && g.y > 72 && g.y < giu), sola = g => Math.min(99, ...S.segni.concat(qui).filter(h => String(h.id) !== String(g.id)).map(h => Math.hypot(h.x - g.x, h.y - g.y)));
  const L = qui.filter(g => !gia.has(String(g.id))).map(g => [sola(g), g]).sort((a, b) => b[0] - a[0])[0]; return L ? [String(L[1].id), R.left + L[1].x, R.top + L[1].y, Math.round(L[0])] : null; }"""
BASSA = ALTRA.replace('g.y > 72', 'g.y > 300') # una fermata in basso, che il foglio aprendosi coprirebbe
async def altra(P, dove): # se nella parte che si vede non ce n'è nessuna si allontana un po'
    for _ in range(3):
        g = await P.evaluate(ALTRA, dove)
        if g: return g
        await P.evaluate("d => document.querySelector(d + ' [data-mz=\"-\"]').click()", dove); await P.wait_for_timeout(500)
    return ['-', 5, 5, 0]
def vedi(P, dove): return P.evaluate(VEDI, dove)
async def foglio(P, dove, come, ms=3000): return await finche(P, "() => { const c = document.querySelector('%s .vc-campo'); return !!c && c.dataset.foglio === '%s'; }" % (dove, come), ms)
def suDiTe(v): # il puntino blu sta al centro della parte di mappa che si vede (tra i tasti in alto e il foglio)
    io, alto = v['io'], (v['striscia'] or {'y': 0})['y'] - (v['mappa'] or {'y': 0})['y']; return bool(io) and abs(io['x'] - v['W'] / 2) < 40 and abs(io['y'] - (56 + alto) / 2) < 40
def dentro(v, g, sopra=0): # un segno della mappa sta nella parte che si vede (sopra il foglio, sotto i tasti in alto)
    return g is not None and 0 < g['x'] < v['W'] and 0 < g['y'] < (v['striscia'] or {'y': 0})['y'] - (v['mappa'] or {'y': 0})['y']
async def giro(P, dove, chi, apre, altrove, linguetta, F, SOLO):
    A = lambda ok, che: atteso(ok, f'{chi}: {che}'); vuoto = {'x': 0, 'y': 0, 'w': 0, 'h': 0, 'b': 0, 'd': 0, 'si': False}
    def r(v, k): return v.get(k) or vuoto
    # 1. la testata delle altre pagine resta quella di prima
    await schermo(P, '16 Pro'); await altrove(); v = await vedi(P, dove); A(not r(v, 'q')['si'] and r(v, 'titolo')['si'] or chi == 'Marco' and not r(v, 'q')['si'], f"fuori da «Cerca» la testata è quella di prima, senza casella ({v['nome']!r}, titolo {r(v, 'titolo')['w']:.0f})")
    # 2. tutta mappa, su ogni schermo di famiglia
    await apre(); ok = await finche(P, vicine(dove), 15000); A(ok, 'aprendo Muoviti la mappa si carica con le fermate vicine'); await P.evaluate(VIA); await P.wait_for_timeout(500)
    for nome in SCHERMI:
        await schermo(P, nome); v = await vedi(P, dove); m, q, t = r(v, 'mappa'), r(v, 'q'), r(v, 'titolo'); quota = m['w'] * m['h'] / (v['W'] * v['H'])
        A(abs(m['x']) <= 1 and abs(m['d'] - v['W']) <= 1 and quota >= .70, f"{nome}: la mappa va da un bordo all'altro e prende almeno il 70% dello schermo ({m['x']:.0f}–{m['d']:.0f} di {v['W']}, {quota:.0%})")
        A(0 <= m['y'] - r(v, 'linguette')['b'] <= 14 and abs(m['b'] - r(v, 'barra')['y']) <= 1.5, f"{nome}: comincia sotto le linguette e finisce alla barra ({r(v, 'linguette')['b']:.0f}, {m['y']:.0f}, {m['b']:.0f}, {r(v, 'barra')['y']:.0f})")
        A(v['giu'] <= 1 and v['lato'] <= 1, f"{nome}: la pagina non scorre, né giù né di lato ({v['giu']}, {v['lato']})")
        A(q['si'] and q['h'] >= 44 and v['qfont'] >= 16 and v['qsu'] and q['w'] >= 200 and q['d'] <= r(v, 'menu')['x'] and q['y'] >= SCHERMI[nome][2] - 2 and q['b'] <= r(v, 'linguette')['y'] + 1 or q['si'] and chi != 'Marco' and q['h'] >= 44 and v['qfont'] >= 16 and v['qsu'] and q['w'] >= 200 and q['d'] <= r(v, 'menu')['x'] and q['y'] >= SCHERMI[nome][2] - 2, f"{nome}: la casella di ricerca sta nella testata, grande quanto serve e libera ({q['x']:.0f}–{q['d']:.0f}, alta {q['h']:.0f}, testo {v['qfont']}, menu a {r(v, 'menu')['x']:.0f})")
        A(not v['nascosto'] and t['w'] <= 2 and v['nome'] in ('Muoviti', 'Trasporti'), f"{nome}: il titolo le lascia il posto ma VoiceOver lo legge ancora ({v['nome']!r}, {t['w']:.0f})")
        A(v['foglio'] == 'chiuso' and 44 <= r(v, 'striscia')['h'] <= 56 and r(v, 'striscia')['b'] <= m['b'] + 1 and not r(v, 'corpo')['si'] and 'fermate vicine' in v['strisciaT'], f"{nome}: sotto resta solo una striscia, con quante fermate ci sono ({v['foglio']}, {r(v, 'striscia')['h']:.0f}, {v['strisciaT']!r})")
        piccoli = [x for x in v['tasti'] if min(x[1:]) < 44]; A(len(v['tasti']) >= 8 and not piccoli, f"{nome}: tutti i tasti sulla mappa sono da 44 punti in su ({len(v['tasti'])}; piccoli: {piccoli})")
        so, tm, st, fo = r(v, 'sopra'), r(v, 'tastiMappa'), r(v, 'striscia'), r(v, 'fonti'); A(so['si'] and so['d'] <= tm['x'] and tm['b'] < st['y'] and fo['si'] and (fo['b'] <= st['y'] or fo['x'] >= st['d']) and 'OpenStreetMap' in v['fontiT'], f"{nome}: niente si copre: tasti in alto, tasti della mappa, fonti e striscia ({so['d']:.0f} ≤ {tm['x']:.0f}, {tm['b']:.0f} < {st['y']:.0f}, fonti {fo['y']:.0f}–{fo['b']:.0f})")
        A(len(v['segni']) >= 2 and all(dentro(v, g) or st['w'] < v['W'] - 30 and 0 < g['x'] < v['W'] for g in v['segni'][:2]), f"{nome}: le fermate vicine sono sulla mappa, nella parte che si vede ({[(round(g['x']), round(g['y'])) for g in v['segni'][:2]]})")
    # la pagina non si sposta nemmeno quando qualcosa chiede di «portare in vista» un pezzo (VoiceOver, un campo che prende il fuoco): le pagine affiancate, più alte, scivolerebbero in su
    await schermo(P, '16 Pro'); y0 = r(await vedi(P, dove), 'mappa')['y']; await P.evaluate("d => document.querySelector(d + ' .vc-striscia button').scrollIntoView({ block: 'start' })", dove); await P.wait_for_timeout(400); y1 = r(await vedi(P, dove), 'mappa')['y']; A(y1 == y0, f"la mappa resta al suo posto anche se si chiede di portare in vista la striscia ({y0:.0f}, {y1:.0f})")
    # 3. il foglio: un tocco lo apre a metà (la mappa resta sopra, coi mezzi in diretta), un altro lo chiude; col dito sale fino in cima e torna giù
    await schermo(P, '16 Pro'); await finche(P, mezzi(dove, "m.length>0"), 6000); v0 = await vedi(P, dove)
    async def tocca(sel):
        try: await P.click(f'{dove} {sel}', timeout=1500); await P.wait_for_timeout(450); return True
        except Exception: return False
    await tocca('.vc-striscia [data-a=foglio]'); v = await vedi(P, dove); st = r(v, 'striscia'); m = r(v, 'mappa')
    A(v['foglio'] == 'mezzo' and v['aperto'] == 'true' and r(v, 'corpo')['si'] and m['h'] * .35 < st['y'] - m['y'] < m['h'] * .55 and v['carte'] and v['carte'][0]['y'] < r(v, 'barra')['y'], f"un tocco sulla striscia apre il foglio a metà: sotto le fermate con gli orari, sopra la mappa ({v['foglio']}, striscia a {st['y'] - m['y']:.0f} di {m['h']:.0f})")
    A([m['x'], m['y'], m['w'], m['h']] == [r(v0, 'mappa')[k] for k in 'xywh'] and v['giu'] <= 1, 'aprendo il foglio la mappa resta grande uguale e la pagina non scorre')
    A(suDiTe(v), f"e il puntino blu resta in vista, al centro della parte libera ({v['io']}, foglio a {st['y'] - m['y']:.0f})")
    A(F.aperti() == 1, f'a foglio aperto a metà i mezzi continuano ad arrivare ({F.aperti()})')
    x, y = st['x'] + 120, st['y'] + 24; await dito(P, x, y, 0, -260); v = await vedi(P, dove); A(v['foglio'] == 'intero' and r(v, 'striscia')['y'] - m['y'] <= 2, f"trascinandolo in su arriva in cima ({v['foglio']}, {r(v, 'striscia')['y'] - m['y']:.0f})")
    ok = await aspetta(P, lambda: F.aperti() == 0, 4000); A(ok, f'con la mappa tutta coperta il collegamento dei mezzi si chiude ({F.aperti()})')
    await dito(P, x, r(v, 'striscia')['y'] + 24, 0, 250); v = await vedi(P, dove); A(v['foglio'] == 'mezzo', f"trascinandolo in giù torna a metà ({v['foglio']})")
    ok = await aspetta(P, lambda: F.aperti() == 1, 5000); A(ok, f'e i mezzi tornano da soli ({F.aperti()})')
    await dito(P, x, r(v, 'striscia')['y'] + 24, 0, 220); v = await vedi(P, dove); A(v['foglio'] == 'chiuso' and not r(v, 'corpo')['si'] and suDiTe(v), f"ancora in giù si chiude, e il puntino blu torna al centro ({v['foglio']}, {v['io']})")
    # la lista scorre nel foglio, non la pagina; dalla cima, tirando giù la lista, il foglio si abbassa
    await tocca('.vc-striscia [data-a=foglio]'); v = await vedi(P, dove); c = r(v, 'corpo'); await dito(P, 200, c['y'] + 200, 0, -150); v = await vedi(P, dove); A(v['scorso'] > 60 and v['scr'] == 0 and v['foglio'] == 'mezzo', f"col dito sulla lista scorre la lista ({v['scorso']:.0f}, pagina {v['scr']})")
    prima = v['scorso']; await P.evaluate("window.dispatchEvent(new Event('mv-tema')); window.VICINO && VICINO.testa && VICINO.testa()"); await tocca('.vc-vivo'); v = await vedi(P, dove); A(v['scorso'] == prima and v['foglio'] == 'mezzo', f"se la pagina si aggiorna la lista resta dov'era ({prima:.0f}, {v['scorso']:.0f})")
    await P.evaluate("d => { const c = document.querySelector(d + ' .vc-corpo'); if (c) c.scrollTop = 0; }", dove); await dito(P, 200, c['y'] + 60, 0, 220); v = await vedi(P, dove); A(v['foglio'] == 'chiuso', f"dalla cima, tirando giù la lista, il foglio si chiude ({v['foglio']})")
    # 4. un tocco su una fermata: foglio a metà con la sua carta in cima, la fermata in vista sopra; la mappa è sempre la stessa
    await P.evaluate("d => { const m = document.querySelector(d + ' .fm-mappa'); if (m) m._prova = 1; }", dove); v = await vedi(P, dove); ultima = v['segni'][-1] if v['segni'] else {'x': 5, 'y': 5, 'id': '-'}; m = r(v, 'mappa')
    await P.touchscreen.tap(m['x'] + ultima['x'], m['y'] + ultima['y']); await P.wait_for_timeout(900); v = await vedi(P, dove); k = next((x for x in v['carte'] if x['sel']), None); g = next((x for x in v['segni'] if x['id'] == ultima['id']), None)
    A(v['foglio'] == 'mezzo' and k and k['cod'] == str(ultima['id']) and 0 <= k['y'] - r(v, 'corpo')['y'] <= 24, f"toccando una fermata sulla mappa si vede subito la sua carta ({ultima['id']}, {v['foglio']}, {k and round(k['y'] - r(v, 'corpo')['y'])})")
    A(dentro(v, g), f"e la fermata resta in vista sopra il foglio ({g and (round(g['x']), round(g['y']))}, foglio a {r(v, 'striscia')['y'] - m['y']:.0f})"); A(await P.evaluate("d => (document.querySelector(d + ' .fm-mappa') || {})._prova === 1", dove), 'la mappa è rimasta la stessa')
    quante = v['strisciaT'].split(' vicine')[0]; g = await altra(P, dove); await P.touchscreen.tap(g[1], g[2]); await P.wait_for_timeout(900); v = await vedi(P, dove); A(v['carte'] and v['carte'][0]['cod'] == g[0] and v['carte'][0]['sel'] and v['strisciaT'].split(' vicine')[0] == quante, f"toccandone una che non è tra le vicine la sua carta va in cima, e la striscia conta sempre solo le vicine ({g}, {v['carte'][:1]}, {v['strisciaT']!r})")
    await tocca('.vc-striscia [data-a=foglio]')
    # 5. la ricerca dalla testata: risultati a tutto foglio mentre si scrive, «cerca» sulla tastiera li porta sulla mappa, ✕ torna alle fermate vicine
    async def cerca(q):
        try: await P.click('header #vcQ', timeout=1500); await P.fill('header #vcQ', q); await P.wait_for_timeout(350); return True
        except Exception: return False
    await cerca('porta nuova'); v = await vedi(P, dove); c = r(v, 'corpo'); A(v['foglio'] == 'intero' and v['attivo'] == 'vcQ' and v['carte'] and c['si'] and v['carte'][0]['b'] < v['H'] * .62 and any('PORTA NUOVA' in str(DATI_N.get(x['cod'], '')).upper() for x in v['carte'][:3]), f"scrivendo, i risultati riempiono la pagina da sopra, dove la tastiera non arriva, e la casella resta attiva ({v['foglio']}, {v['attivo']!r}, {[x['cod'] for x in v['carte'][:3]]})")
    await P.keyboard.type(' x'); await P.keyboard.press('Backspace'); await P.keyboard.press('Backspace'); v = await vedi(P, dove); A(v['qval'] == 'porta nuova' and v['attivo'] == 'vcQ', f"si continua a scrivere senza perdere la casella ({v['qval']!r})")
    await P.keyboard.press('Enter'); await P.wait_for_timeout(600); v = await vedi(P, dove); primi = [x for x in v['segni'] if str(x['id']) in [y['cod'] for y in v['carte'][:4]]]
    A(v['foglio'] == 'mezzo' and v['attivo'] != 'vcQ' and v['qval'] == 'porta nuova' and len(primi) >= 2 and all(dentro(v, g) for g in primi), f"con «cerca» i risultati sono sulla mappa, nella parte che si vede ({v['foglio']}, {[(x['id'], round(x['x']), round(x['y'])) for x in primi]})")
    if v['carte']:
        cod = v['carte'][1]['cod'] if len(v['carte']) > 1 else v['carte'][0]['cod']; await tocca(f'.vc-card[data-cod="{cod}"] .vc-h b'); v = await vedi(P, dove); g = next((x for x in v['segni'] if str(x['id']) == cod), None); A(v['foglio'] == 'mezzo' and dentro(v, g) and any(x['sel'] and x['cod'] == cod for x in v['carte']), f"toccando il nome di una fermata trovata la si vede sulla mappa ({cod})")
    quante = v['strisciaT'].split(' trovate')[0]; g = await altra(P, dove); await P.touchscreen.tap(g[1], g[2]); await P.wait_for_timeout(900); v = await vedi(P, dove)
    A(v['carte'] and v['carte'][0]['cod'] == g[0] and v['carte'][0]['sel'] and v['qval'] == 'porta nuova' and v['strisciaT'].split(' trovate')[0] == quante, f"con una ricerca aperta, toccando sulla mappa un'altra fermata si vede la sua carta, in cima ai risultati ({g}, {v['carte'][:1]}, {v['strisciaT']!r})")
    await P.click('header #vcQ'); await P.keyboard.press('End'); await P.keyboard.press('Backspace'); await P.wait_for_timeout(300); v = await vedi(P, dove); A(v['carte'] and g[0] not in [x['cod'] for x in v['carte']], 'riprendendo a scrivere restano solo i risultati')
    await cerca('lingotto'); v = await vedi(P, dove); await dito(P, 120, r(v, 'striscia')['y'] + 24, 0, 270); await P.wait_for_timeout(500); v = await vedi(P, dove); primi = [x for x in v['segni'] if str(x['id']) in [y['cod'] for y in v['carte'][:4]]]
    A(v['foglio'] == 'mezzo' and v['attivo'] != 'vcQ' and len(primi) >= 2 and all(dentro(v, x) for x in primi), f"anche abbassando il foglio col dito, senza «cerca», i risultati sono in vista sulla mappa ({v['foglio']}, {[(x['id'], round(x['x']), round(x['y'])) for x in primi]})")
    try: await P.click('header .vc-q button', timeout=1500)
    except Exception: pass
    await P.wait_for_timeout(700); v = await vedi(P, dove); A(v['qval'] == '' and v['foglio'] == 'chiuso' and suDiTe(v) and not any(b[0].startswith('Cancella') for b in v['tasti']), f"✕ svuota la casella: tornano la mappa su di te e le fermate vicine ({v['qval']!r}, {v['foglio']}, {v['io']})")
    # un nome che c'è in tanti posti («castello»): si vedono bene i più vicini, non un puntino per tutta la provincia
    await cerca('castello'); await P.keyboard.press('Enter'); await P.wait_for_timeout(600); v = await vedi(P, dove); primi = [x for x in v['segni'] if str(x['id']) in [y['cod'] for y in v['carte'][:2]]]
    A(len(v['carte']) > 6 and v['s'] > .15 and len(primi) == 2 and all(dentro(v, g) for g in primi), f"cercando un nome che c'è in tanti posti si vedono bene i più vicini ({v['s']:.3f} punti al metro, {[(x['id'], round(x['x']), round(x['y'])) for x in primi]})")
    await P.click('header .vc-q button'); await P.wait_for_timeout(500)
    # 6. preferite
    await P.evaluate("() => Object.keys(localStorage).concat(['mv-preferite', 'preferite']).length"); await tocca('.vc-striscia [data-a=foglio]'); v = await vedi(P, dove); due = [x['cod'] for x in v['carte'][:2]]
    for c in due: await P.evaluate("([d, c]) => { const b = document.querySelector(`${d} .vc-card[data-cod='${c}'] [data-star]`); if (b) b.click(); }", [dove, c])
    await tocca('.vc-striscia [data-a=foglio]'); await tocca('.vc-sopra [data-modo=preferiti]'); v = await vedi(P, dove); A(v['foglio'] == 'mezzo' and sorted(x['cod'] for x in v['carte']) == sorted(due) and due and all(dentro(v, g) for g in v['segni']) and 'preferite' in v['strisciaT'], f"«Preferiti»: le fermate salvate nel foglio e sulla mappa ({[x['cod'] for x in v['carte']]}, {v['strisciaT']!r})")
    for c in due: await P.evaluate("([d, c]) => { const b = document.querySelector(`${d} .vc-card[data-cod='${c}'] [data-star]`); if (b) b.click(); }", [dove, c])
    await tocca('.vc-sopra [data-modo=vicine]')
    # 7. senza mappa resta la lista che scorre, con la casella al suo posto; la scelta si ricorda; poi si riaccende
    await tocca('.vc-sopra [data-a=mappa]'); v = await vedi(P, dove); A(v['mappa'] is None and len(v['carte']) >= 2 and v['giu'] > 50 and r(v, 'q')['si'], f"mappa spenta: la lista scorre nella pagina e la casella resta in alto (carte {len(v['carte'])}, {v['giu']})"); ok = await aspetta(P, lambda: F.aperti() == 0, 4000); A(ok, 'e i mezzi non si ascoltano più')
    try: await P.click(f'{dove} [data-a=mappa]', timeout=1500)
    except Exception: pass
    ok = await finche(P, vicine(dove), 5000); await P.wait_for_timeout(400); v = await vedi(P, dove); A(ok and v['foglio'] is not None and v['giu'] <= 1, f"riaccesa, torna a tutta pagina ({v['foglio']}, {v['giu']})")
    # 8. una linea aperta: la pagina della linea scorre come prima, la casella resta su; si torna alla mappa
    await cerca('10'); await tocca('.vc-ltro [data-linea]'); v = await vedi(P, dove); t = await P.inner_text(dove); A(v['campo'] is None and 'Linea 10' in t and '‹ Cerca' in t and r(v, 'q')['si'], f"aperta una linea si vede il suo percorso, con la casella ancora in alto ({t[:40]!r})")
    await P.click('header .vc-q button'); await P.wait_for_timeout(700); v = await vedi(P, dove); A(v['foglio'] == 'chiuso' and suDiTe(v), f"✕ con una linea aperta: si torna alla mappa, col puntino blu al centro ({v['foglio']}, {v['io']})")
    await cerca('10'); await tocca('.vc-ltro [data-linea]'); await tocca('[data-a=linee]'); v = await vedi(P, dove); A(v['qval'] == '10' and v['carte'], f"tornando indietro c'è ancora quello che si cercava ({v['qval']!r})")
    await altrove(); await apre(); await finche(P, vicine(dove), 6000); await P.wait_for_timeout(500); v = await vedi(P, dove); A(v['qval'] == '' and v['foglio'] == 'chiuso', f"uscendo e rientrando si riparte dalla mappa pulita ({v['qval']!r}, {v['foglio']})")
    # 9. le altre linguette: testata e altezza di prima
    for n in linguetta:
        await P.evaluate("n => { const b = [...document.querySelectorAll('.pgt button')].filter(x => x.offsetHeight).find(x => x.innerText.includes(n)); if (b) b.click(); }", n); await P.wait_for_timeout(700); v = await vedi(P, dove); A(not r(v, 'q')['si'] and r(v, 'titolo')['si'] and r(v, 'titolo')['w'] > 60, f"«{n}»: niente casella, il titolo è tornato ({r(v, 'titolo')['w']:.0f})")
    await P.evaluate("() => [...document.querySelectorAll('.pgt button')].filter(x => x.offsetHeight).find(x => x.innerText.includes('Cerca')).click()"); await finche(P, vicine(dove), 6000); await P.wait_for_timeout(900); v = await vedi(P, dove); A(r(v, 'q')['si'] and v['giu'] <= 1, f"tornando su «Cerca» la casella e la mappa ci sono di nuovo ({v['giu']})")
    # 10. trascinare in basso: sulla mappa la muove, dalla testata aggiorna
    P.agg = 0; await P.evaluate("() => { window.__agg = 0; const f = FM.aggiornaOra; if (!window.__era) { window.__era = f; FM.aggiornaOra = (...a) => { window.__agg++; return f(...a); }; } }"); s0 = (await vedi(P, dove)); await dito(P, 200, 380, 0, 170); v = await vedi(P, dove); A(await P.evaluate('window.__agg') == 0 and v['my'] != s0['my'], 'trascinando la mappa si muove la mappa, non parte l\'aggiornamento')
    l = r(v, 'linguette'); await dito(P, l['x'] + 60, l['y'] + 20, 0, 190); A(await P.evaluate('window.__agg') == 1, f"trascinando in giù dalla testata si aggiorna ({await P.evaluate('window.__agg')})"); await P.wait_for_timeout(2200)
    q = r(v, 'q'); await dito(P, q['x'] + 90, q['y'] + 20, 0, 190); a2 = await P.evaluate('window.__agg'); await P.wait_for_timeout(2200); await P.click('header #vcQ'); await dito(P, q['x'] + 90, q['y'] + 20, 0, 190); a3 = await P.evaluate('window.__agg'); await P.evaluate('document.activeElement.blur()')
    A(a2 == 2 and a3 == 2, f"anche partendo dalla casella, che nella testata prende quasi tutto il posto; mentre ci si scrive no, lì il dito sposta il cursore ({a2}, {a3})"); await P.wait_for_timeout(400)
    # 11. ◎ rimette la mappa su di te, con la posizione di adesso
    await P.context.set_geolocation({'latitude': 45.0760, 'longitude': 7.6700}); await P.evaluate("d => document.querySelector(d + ' [data-mz=c]').click()", dove); await P.wait_for_timeout(900); v = await vedi(P, dove); A(v['io'] and abs(v['io']['x'] - v['W'] / 2) < 30 and abs(v['io']['y'] - (r(v, 'striscia')['y'] - r(v, 'mappa')['y']) / 2) < 60, f"◎ prende la posizione di adesso e ci porta la mappa ({v['io']})"); await P.context.set_geolocation({'latitude': 45.0711, 'longitude': 7.6857})
    # 12. in diretta: si legge quanti mezzi arrivano; cade il collegamento e lo si legge, un tocco riprova subito
    ok = await finche(P, "() => /in diretta/.test((document.querySelector('%s .vc-vivo') || {}).innerText || '')" % dove, 6000); v = await vedi(P, dove); A(ok and str(len(F.mem)) in v['vivo'] and v['vivo'] in re.sub(r'\s+', ' ', v['vivoVO']), f"si legge che la mappa è in diretta e con quanti mezzi, e VoiceOver lo dice ({v['vivo']!r}, {v['vivoVO']!r}, dovevano essere {len(F.mem)})")
    F.modo = 'chiude'; F.cade(); ok = await finche(P, "() => /ricollego/.test((document.querySelector('%s .vc-vivo') || {}).innerText || '')" % dove, 5000); v = await vedi(P, dove); A(ok, f"cade il collegamento: lo si legge ({v['vivo']!r})"); await P.wait_for_timeout(3500)
    F.modo = 'ok'; n = F.n('APRE'); await tocca('.vc-vivo'); ok = F.n('APRE') > n; ok2 = await finche(P, "() => /in diretta/.test((document.querySelector('%s .vc-vivo') || {}).innerText || '')" % dove, 4000); A(ok and ok2, f"un tocco riprova subito, senza aspettare ({F.n('APRE') - n})")
    # 13. su iPad il foglio è un riquadro di lato: anche tutto aperto la mappa si vede, e i mezzi restano in diretta
    await schermo(P, 'iPad 11'); await tocca('.vc-striscia [data-a=foglio]'); v = await vedi(P, dove); st = r(v, 'striscia'); A(v['foglio'] == 'mezzo' and st['w'] <= 460 and r(v, 'corpo')['si'], f"iPad: il foglio è un riquadro di lato ({st['w']:.0f} punti)"); await dito(P, st['x'] + 80, st['y'] + 24, 0, -420); await P.wait_for_timeout(1500); v = await vedi(P, dove)
    A(v['foglio'] == 'intero' and F.aperti() == 1 and r(v, 'sopra')['b'] <= r(v, 'striscia')['y'], f"iPad: anche tutto aperto la mappa accanto resta in diretta ({v['foglio']}, {F.aperti()})"); await schermo(P, '16 Pro')
    # 14. col telefono girato la mappa è bassa: la striscia si vede lo stesso, niente finisce sotto i bordi, e delle fermate si legge qualcosa
    await altrove(); await apre(); await finche(P, vicine(dove), 6000)
    for nome in DI_LATO:
        await schermo(P, nome); await P.wait_for_timeout(300); v = await vedi(P, dove); m, st, so, tm, b = r(v, 'mappa'), r(v, 'striscia'), r(v, 'sopra'), r(v, 'tastiMappa'), r(v, 'barra')['y']; L = DI_LATO[nome][4]
        A(v['foglio'] == 'chiuso' and abs(m['b'] - b) <= 1.5 and st['si'] and st['b'] <= b + 1 and st['y'] > m['y'] + 90 and v['giu'] <= 1, f"{nome}: la mappa finisce alla barra e la striscia si vede (mappa {m['y']:.0f}–{m['b']:.0f}, striscia {st['y']:.0f}–{st['b']:.0f}, barra {b:.0f})")
        A(so['x'] >= L and tm['d'] <= v['W'] - L and st['x'] >= L - 1 and tm['b'] <= b and r(v, 'fonti')['x'] >= L and r(v, 'fonti')['d'] <= v['W'] - L, f"{nome}: tasti e striscia stanno dentro i bordi di sicurezza ({so['x']:.0f}, {tm['d']:.0f}, {st['x']:.0f}, fonti {r(v, 'fonti')['x']:.0f}, bordo {L})")
        await tocca('.vc-striscia [data-a=foglio]'); v = await vedi(P, dove); A(v['foglio'] == 'mezzo' and v['carte'] and v['carte'][0]['y'] + 40 <= b and F.aperti() == 1, f"{nome}: aperto il foglio si legge la prima fermata, e i mezzi restano in diretta ({v['carte'][:1]}, barra {b:.0f}, {F.aperti()})")
        st = r(v, 'striscia'); await dito(P, st['x'] + 60, st['y'] + 24, 0, -110); v = await vedi(P, dove); A(v['foglio'] == 'intero' and b - r(v, 'corpo')['y'] >= 120 and F.aperti() == 1, f"{nome}: trascinato in su prende tutta l'altezza ({b - r(v, 'corpo')['y']:.0f} punti per l'elenco)")
        await tocca('.vc-striscia [data-a=foglio]')
        if (await vedi(P, dove))['foglio'] != 'chiuso': await tocca('.vc-striscia [data-a=foglio]')
    await schermo(P, '16 Pro')
DATI_N = {str(f[0]): f[1] for f in DATI['fermate']}
def semina(F):
    F.mem.update({'/15/2801': [45.0716, 7.6861, 45, 20, 1, 0, 5], '/13B/2851': [45.0722, 7.6842, 270, 10, 1, 1, 5], '/56/12': [45.0719, 7.6880, None, None, 1, 1, 5], '/55/901': [45.0702, 7.6872, 0, 10, 1, 1, 5], '/4/2802': [45.0688, 7.6816, 180, 10, 1, 1, 5]})
async def fresco(P, F): # i mezzi mandano una posizione nuova ogni secondo, come nella realtà
    while True:
        await asyncio.sleep(1)
        for k, v in list(F.mem.items()): F.pubblica(k, v)
async def marco(b):
    R, e = await ctx3(b); F = Finto(); semina(F); await R.route_web_socket(MEZZI_FINTI, F.su); R.mappe = []; R.on('request', lambda q: R.mappe.append(q.url) if '/muoviti/mappa/' in q.url else None)
    await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_function("() => !!window.VICINO && !!window.FM_TAB", timeout=8000); await R.wait_for_timeout(1500)
    # primo avvio, su Oggi: la mappa non si scarica finché non serve
    t = await R.evaluate('FM_TAB()'); atteso(t != 'muoviti' and not R.mappe, f'primo avvio su Oggi: la mappa non si scarica finché non si apre Muoviti ({t}, {len(R.mappe)} richieste)')
    await R.evaluate(VIA); return R, e, F
async def primo(b, pronto, vai):
    R, e, F = await marco(b); await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1300); await R.evaluate(VIA); vai['R'] = R; pronto.set()
    async def apre(): await R.evaluate(TAB % 'muoviti'); await R.wait_for_timeout(300)
    async def altrove(): await R.evaluate(TAB % 'oggi'); await R.wait_for_timeout(300)
    f = asyncio.ensure_future(fresco(R, F))
    try: await giro(R, MV, 'Marco', apre, altrove, ('Percorso', 'Metro', 'Altro'), F, None)
    finally: f.cancel()
    atteso(not e, f'Marco: nessun errore ({e[:2]})')
async def secondo(b, pronto, vai):
    await pronto.wait(); E, e = await entra(b, vai['R'], 'a'); F = Finto(); semina(F); await E.route_web_socket(MEZZI_FINTI, F.su); await E.reload(); await E.wait_for_timeout(1200); await E.evaluate(VIA)
    async def apre(): await E.evaluate("document.querySelector('#nav [data-k=trasporti]').click()"); await E.wait_for_timeout(300)
    async def altrove(): await E.evaluate("apri('casa')"); await E.wait_for_timeout(300)
    f = asyncio.ensure_future(fresco(E, F))
    try: await giro(E, FA, 'app personale', apre, altrove, ('Percorso', 'Metro', 'Altro'), F, None)
    finally: f.cancel()
    atteso(not e, f'app personale: nessun errore ({e[:2]})')
async def negato(b):
    """senza posizione: la mappa c'è lo stesso (con i mezzi), il tasto per trovarla è sopra, e da sola non la si chiede"""
    R, e = await ctx3(b, geo=False); F = Finto(); semina(F); await R.route_web_socket(MEZZI_FINTI, F.su); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_function("() => !!window.VICINO && !!window.FM_TAB", timeout=8000); await R.wait_for_timeout(700); await R.evaluate(VIA); await schermo(R, '16 Pro'); await R.evaluate(TAB % 'muoviti')
    ok = await finche(R, "() => /Trova le fermate vicine/.test((document.querySelector('#vic-fermate .vc-sopra') || {}).innerText || '')", 8000); v = await vedi(R, MV); so = v['sopra'] or {'b': 999, 'd': 999}
    atteso(ok and 'resta' in v['sopraT'] or ok and 'posizione' in v['sopraT'], f"senza posizione: sopra la mappa c'è il tasto per trovarla e perché serve ({v['sopraT'][:160]!r})"); atteso('centro di Torino' in v['sopraT'] and v['foglio'] == 'chiuso' and v['mappa'] is not None and so['b'] < 420, f"si vede il centro di Torino, a tutta mappa ({so['b']:.0f})")
    ok = await aspetta(R, lambda: F.aperti() == 1, 6000); atteso(ok, 'e i mezzi in movimento ci sono lo stesso')
    # col foglio a metà resta poca mappa, tra il riquadro e il foglio: il riquadro si riduce al tasto e i mezzi restano
    await R.click(f'{MV} .vc-striscia [data-a=foglio]'); await R.wait_for_timeout(3500); v = await vedi(R, MV); m = await R.evaluate(stato(MV)); alto = v['sopra']['b'] - v['mappa']['y']
    atteso(v['foglio'] == 'mezzo' and F.aperti() == 1 and len(m['mezzi']) + len(m['altri']) >= 4, f"anche aprendo il foglio a metà i mezzi restano in diretta ({v['foglio']}, {F.aperti()}, {len(m['mezzi'])} e {len(m['altri'])} mezzi)")
    atteso(alto <= 130 and 'Trova le fermate vicine' in v['sopraT'], f"e il riquadro si riduce al tasto, per lasciare libera la mappa ({alto:.0f} punti)")
    m = await R.evaluate("d => { const r = document.querySelector(d + ' .fm-mappa').getBoundingClientRect(); return [r.left, r.top, r.width]; }", MV); await R.click(f'{MV} .vc-striscia [data-a=foglio]'); await R.wait_for_timeout(500); g = await R.evaluate(BASSA, MV); await R.touchscreen.tap(g[1], g[2]); await R.wait_for_timeout(1200); v = await vedi(R, MV); k = next((x for x in v['segni'] if str(x['id']) == g[0]), None); so = v['sopra']
    atteso(v['foglio'] == 'mezzo' and v['carte'] and v['carte'][0]['cod'] == g[0] and k and so['b'] - m[1] < k['y'] < v['striscia']['y'] - m[1] and F.aperti() == 1, f"senza posizione, toccando una fermata sulla mappa: la sua carta nel foglio, e lei in vista tra il riquadro e il foglio ({g}, {k and round(k['y'])}, tra {so['b'] - m[1]:.0f} e {v['striscia']['y'] - m[1]:.0f}, {F.aperti()})")
    await R.click(f'{MV} .vc-sopra [data-a=trova]'); await R.wait_for_timeout(700); v = await vedi(R, MV); atteso('osizione' in v['sopraT'].replace('Trova le fermate vicine', ''), f"se la posizione non arriva il perché si legge comunque ({v['sopraT'][-90:]!r})")
    atteso(not e, f'senza posizione: nessun errore ({e[:2]})')
async def lenta(b):
    """rete lenta: l'elenco delle fermate si chiede una volta sola, anche se intanto si cambia pagina o si comincia a scrivere"""
    R, e = await ctx3(b); F = Finto(); semina(F); await R.route_web_socket(MEZZI_FINTI, F.su); chieste = []; R.on('request', lambda q: chieste.append(q.url) if q.url.split('?')[0].endswith('/fermate.json') else None)
    async def piano(x): await asyncio.sleep(2.5); await x.continue_()
    await R.route('**/fermate.json*', piano); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_function("() => !!window.VICINO && !!window.FM_TAB", timeout=8000); await R.wait_for_timeout(300); await R.evaluate(VIA)
    for t in ('muoviti', 'oggi', 'muoviti'): await R.evaluate(TAB % t); await R.wait_for_timeout(150)
    try: await R.click('header #vcQ', timeout=1500); await R.keyboard.type('castello')
    except Exception: pass
    ok = await finche(R, "() => document.querySelectorAll('#vic-fermate .vc-card').length > 0", 15000); atteso(ok and len(chieste) == 1, f"con la rete lenta l'elenco delle fermate si chiede una volta sola ({len(chieste)})"); atteso(not e, f'rete lenta: nessun errore ({e[:2]})')
async def orari(b):
    """gli orari: a foglio aperto si richiedono ogni mezzo minuto, compresi quelli della fermata scelta; a foglio chiuso ogni minuto"""
    R, e = await ctx3(b); F = Finto(); semina(F); await R.route_web_socket(MEZZI_FINTI, F.su); chieste = []; R.on('request', lambda q: chieste.append(re.search(r'(?:palina|stop)=(\w+)', q.url).group(1)) if re.search(r'gtt\.to\.it.*(?:palina|stop)=', q.url) else None)
    await R.clock.install(); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_function("() => !!window.VICINO && !!window.FM_TAB", timeout=8000); await R.wait_for_timeout(700); await R.evaluate(VIA); await schermo(R, '16 Pro'); await R.evaluate(TAB % 'muoviti'); await finche(R, vicine(MV), 12000); await R.wait_for_timeout(900)
    async def passano(sec):
        n = len(chieste)
        for _ in range(sec // 10): await R.clock.run_for(10000); await R.wait_for_timeout(120)
        return chieste[n:]
    c = await passano(60); chiuso = len(c)
    try: await R.click(f'{MV} .vc-striscia [data-a=foglio]', timeout=1500)
    except Exception: pass
    await R.wait_for_timeout(500); v = await vedi(R, MV); ultima = v['carte'][-1]['cod'] if v['carte'] else '-'; await passano(30); c = await passano(60); per = max((c.count(x) for x in set(c)), default=0)
    atteso(chiuso > 0 and per >= 2 and len(set(c)) >= 5, f'a foglio aperto gli orari si richiedono ogni 30 secondi (in un minuto {per} volte per fermata, {len(set(c))} fermate; a foglio chiuso {chiuso} richieste)')
    await R.evaluate("([d, c]) => { const b = document.querySelector(`${d} .vc-card[data-cod='${c}'] .vc-h b`); if (b) b.click(); }", [MV, ultima]); await R.wait_for_timeout(500); c = await passano(60); atteso(ultima in c, f'anche quelli della fermata scelta, dovunque sia in elenco ({ultima}: {c.count(ultima)})'); atteso(not e, f'orari: nessun errore ({e[:2]})')
async def dita(b):
    """il dito sul foglio mentre i dati continuano ad arrivare (posizioni di continuo, elenco riscritto): lasciandolo il foglio sta sempre in una delle sue tre
    misure, mai a mezza strada; un tocco va sempre a segno"""
    import random
    R, e = await ctx3(b); F = Finto(); semina(F); await R.route_web_socket(MEZZI_FINTI, F.su); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_function("() => !!window.VICINO && !!window.FM_TAB", timeout=8000); await R.wait_for_timeout(700); await R.evaluate(VIA); await schermo(R, '16 Pro'); await R.evaluate(TAB % 'muoviti'); await finche(R, vicine(MV), 12000); await R.wait_for_timeout(700)
    # l'elenco e la striscia si riscrivono di continuo: un orario nuovo ogni 60 millesimi, un mezzo in più o in meno ogni 200
    await R.evaluate("() => { let n = 0; setInterval(() => { n++; const o = FM.orari.nota; document.querySelectorAll('.vc-corpo .vc-t').forEach(x => { x.dataset.n = n; }); VICINO.pagina('cerca', document.getElementById('vic-fermate')); }, 60); }")
    async def via_vai():
        k = 0
        while True:
            await asyncio.sleep(.2); k += 1; F.mem.pop('/4/9%03d' % (k - 1), None); F.pubblica('/4/9%03d' % k, [45.0700 + (k % 5) * .0004, 7.6840, 10, 10, 1, 1, 5])
            if k % 2: F.pubblica('/6/8%03d' % k, [45.0705, 7.6870 + (k % 7) * .0003, 10, 10, 1, 1, 5])
    f = asyncio.ensure_future(via_vai()); caso = random.Random(27); male = []; VED = "d => { const c = document.querySelector(d + ' .vc-campo'), f = c.querySelector('.vc-foglio'), m = c.getBoundingClientRect(); return [c.dataset.foglio, f.getBoundingClientRect().top - m.top, m.height, c.className, f.style.transform, c.querySelector('.vc-corpo').scrollTop, m.top]; }"
    s = await cdp(R)
    try:
        for giro_ in range(36):
            come, y, h, _, _, sc, y0 = await R.evaluate(VED, MV); da = y0 + min(y, h - 48) + (22 if caso.random() < .6 or come == 'chiuso' else caso.uniform(90, 200)); x = caso.uniform(30, 370); dy = caso.choice([-1, 1]) * caso.uniform(4, 480); dx = caso.uniform(-30, 30); passi = caso.randint(2, 14); ms = caso.choice([8, 16, 40]); chiude = caso.choice(['touchEnd'] * 4 + ['touchCancel'])
            da = min(da, y0 + h - 8); await s.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': da, 'id': 1}]})
            due = passi // 2 if passi > 4 and caso.random() < .4 else 99 # a metà strada si appoggia un altro dito, o il palmo
            for k in range(1, passi + 1):
                P_ = [{'x': x + dx * k / passi, 'y': max(80, min(860, da + dy * k / passi)), 'id': 1}] + ([{'x': 200, 'y': 760, 'id': 2}] if k >= due else [])
                await R.wait_for_timeout(ms); await s.send('Input.dispatchTouchEvent', {'type': 'touchStart' if k == due else 'touchMove', 'touchPoints': P_})
            await s.send('Input.dispatchTouchEvent', {'type': chiude, 'touchPoints': []}); await R.wait_for_timeout(620)
            come, y, h, cl, tr, sc, _ = await R.evaluate(VED, MV); giusto = {'chiuso': h - 48, 'mezzo': h - round(h * .56), 'intero': 0}[come]
            if abs(y - giusto) > 1.5 or 'mossa' in cl or tr: male.append((giro_, come, round(y), round(giusto), cl, tr, round(dy), chiude))
        atteso(not male, f'36 trascinamenti a caso mentre arrivano dati di continuo: il foglio sta sempre in una delle sue tre misure ({male[:4]})')
        # due dita: il foglio segue quello che ha cominciato, anche quando l'altro si alza
        async def dita2(tipo, *pp): await s.send('Input.dispatchTouchEvent', {'type': tipo, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, x, y in pp]}); await R.wait_for_timeout(30)
        await R.evaluate("d => { const c = document.querySelector(d + ' .vc-campo'); for (let i = 0; i < 2 && c.dataset.foglio !== 'mezzo'; i++) c.querySelector('[data-a=foglio]').click(); }", MV); await R.wait_for_timeout(500); come, y, h, *_, y0 = await R.evaluate(VED, MV); a = y0 + y + 24; Y = []
        await dita2('touchStart', (1, 100, a)); await dita2('touchMove', (1, 100, a - 30)); await dita2('touchMove', (1, 100, a - 60)); Y.append((await R.evaluate(VED, MV))[1]); await dita2('touchStart', (1, 100, a - 60), (2, 300, 740)); await dita2('touchMove', (1, 100, a - 90), (2, 300, 744)); Y.append((await R.evaluate(VED, MV))[1])
        await dita2('touchMove', (1, 100, a - 90)); await dita2('touchMove', (1, 100, a - 120)); Y.append((await R.evaluate(VED, MV))[1]); await dita2('touchEnd'); await R.wait_for_timeout(500); come2, y2, h, cl, tr, *_ = await R.evaluate(VED, MV)
        atteso([round(y - q) for q in Y] == [60, 90, 120] and come == 'mezzo' and abs(y2 - {'chiuso': h - 48, 'mezzo': h - round(h * .56), 'intero': 0}[come2]) < 1.5 and not tr and 'mossa' not in cl, f"un secondo dito, o il palmo, non ferma il foglio: segue il primo e poi va al suo posto ({[round(y - q) for q in Y]}, {come2}, {tr!r})")
        # un dito che appoggiandosi scende di un paio di punti sta per scorrere l'elenco, non per abbassare il foglio: su iPhone fermare quel primo movimento fermerebbe lo scorrimento
        F_ = "([d, passi]) => { const c = document.querySelector(d + ' .vc-corpo'), q = c.querySelector('.vc-card') || c; c.scrollTop = 0; const r = q.getBoundingClientRect(); let y = r.top + 30; const via = (k, n) => { const t = new Touch({ identifier: 77, target: q, clientX: 150, clientY: y }), e = new TouchEvent(k, { bubbles: true, cancelable: true, touches: n ? [t] : [], changedTouches: [t] }); q.dispatchEvent(e); return e.defaultPrevented; }; via('touchstart', 1); const o = passi.map(d => { y += d; return via('touchmove', 1); }); via('touchend', 0); return o; }"
        o = [await R.evaluate(F_, [MV, x]) for x in ([2, -12, -20], [5, 6, 10])]; await R.wait_for_timeout(500); atteso(o[0] == [False] * 3 and o[1] == [True] * 3, f"un tremolio del dito non blocca lo scorrimento dell'elenco, un gesto in giù abbassa il foglio ({o})")
        # i tocchi: la striscia apre e chiude ogni volta, anche se in quel momento si riscrive
        await R.evaluate("d => { const c = document.querySelector(d + ' .vc-campo'); if (c.dataset.foglio !== 'chiuso') { if (c.dataset.foglio === 'intero') c.querySelector('[data-a=foglio]').click(); c.querySelector('[data-a=foglio]').click(); } }", MV); await R.wait_for_timeout(500); visti = []
        for _ in range(8):
            come, y, h, *_, y0 = await R.evaluate(VED, MV); punto = {'x': 60, 'y': y0 + min(y, h - 48) + 26}; await s.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [punto]}); await R.wait_for_timeout(90); await s.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await R.wait_for_timeout(450); visti.append((await R.evaluate(VED, MV))[0])
        atteso(visti == ['mezzo', 'chiuso'] * 4, f'otto tocchi sulla striscia: apre e chiude ogni volta ({visti})')
        # con la tastiera aperta certe versioni di iOS dicono una finestra più bassa, e la correggono quando è già sparita: la mappa non deve accorciarsi
        alta = lambda: R.evaluate("d => Math.round(document.querySelector(d + ' .vc-campo').getBoundingClientRect().height)", MV); H = [await alta()]; await R.click('header #vcQ')
        await R.evaluate("() => { window._ih = Object.getOwnPropertyDescriptor(window, 'innerHeight'); Object.defineProperty(window, 'innerHeight', { get: () => 538, configurable: true }); dispatchEvent(new Event('resize')); }"); await R.keyboard.type('castello'); await R.wait_for_timeout(300); H.append(await alta())
        await R.keyboard.press('Enter'); await R.wait_for_timeout(300); H.append(await alta()); await R.evaluate("() => Object.defineProperty(window, 'innerHeight', window._ih)"); await R.wait_for_timeout(200); H.append(await alta())
        atteso(H[0] > 600 and len(set(H)) == 1, f'aprendo e chiudendo la tastiera la mappa resta alta uguale ({H})')
    finally: f.cancel()
    atteso(not e, f'dita: nessun errore ({e[:2]})')
async def main():
    global ctx; ctx = ctx3 # anche l'app personale ha la posizione
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); pronto = asyncio.Event(); vai = {}
        solo = os.environ.get('SCENE', 'Marco,app personale,senza posizione,orari,dita,rete lenta').split(','); tutte = {'Marco': lambda: primo(b, pronto, vai), 'app personale': lambda: secondo(b, pronto, vai), 'senza posizione': lambda: negato(b), 'orari': lambda: orari(b), 'dita': lambda: dita(b), 'rete lenta': lambda: lenta(b)}
        for f, x in zip(solo, await asyncio.gather(*[tutte[k]() for k in solo], return_exceptions=True)):
            if x: atteso(False, f'{f}: la prova si è fermata: {type(x).__name__} {str(x)[:300]}'); pronto.set()
        await b.close()
    print('falliti', len(FALLITI)); sys.exit(1 if FALLITI else 0)
asyncio.run(main())
