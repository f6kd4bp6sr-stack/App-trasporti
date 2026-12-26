import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'leggibile.py'), encoding='utf-8').read())
"""Oggi compatta, nell'app di Marco e in quelle di famiglia (26/12/2026), coi bordi veri degli iPhone di famiglia. «Fermate vicine»: due righe per fermata, i numeri larghi uguali
e i nomi in colonna, un tasto solo in testa (l'ora una volta sola; un tocco rifà posizione e orari), la stessa altezza prima e dopo l'arrivo degli orari.
I riquadri sono alti quanto quello che dicono: data corta su una riga, niente zeri giganti, niente parole ripetute."""
LUNGHI = {'a': 'Mariangela', 'b': 'Benedetta', 'c': 'Costantino', 'd': 'Domenico', 'e': 'Elisabetta', 'f': 'Francesco'}
DATI = json.load(open(os.path.join(RADICE_PROVE, 'muoviti', 'fermate.json'), encoding='utf-8')); FERMATE = {f[0]: f for f in DATI['fermate']}
_M = next(f for f in DATI['fermate'] if 'BENGASI' in f[1] and any(DATI['linee'][i][1] == 'metro' for i in f[4])); QUI1, QUI2 = {'latitude': 45.0711, 'longitude': 7.6857}, {'latitude': _M[2] / 1e5, 'longitude': _M[3] / 1e5} # il centro e il capolinea della metro, lontani tra loro
GTT = {'giu': False, 'chieste': [], 'via': None, 'tre': False, 'metro': (('FERMI', 3), ('BENGASI', 5))}
async def gtt_o(route):
    """ogni fermata risponde con le prime due delle sue linee vere (la metro con le due direzioni); le altre non hanno passaggi"""
    m = re.search(r'(?:palina|stop)=(\w+)', route.request.url)
    if not m or 'meteo' in route.request.url: return await route.abort()
    GTT['chieste'].append(m.group(1))
    if GTT['via']: await GTT['via'].wait()
    if GTT['giu']: return await route.abort()
    if GTT['tre']: return await route.fulfill(json=[{'Linea': n, 'Direzione': '', 'Passaggi': hm(k) + ';', 'PassaggiRT': []} for n, k in (('STAR 2', 14), ('16 CD', 27), ('N04', 38))])
    L = [DATI['linee'][i] for i in FERMATE[m.group(1)][4]]
    if any(l[1] == 'metro' for l in L): return await route.fulfill(json=[{'Linea': 'METRO', 'Direzione': d, 'Passaggi': hm(k) + ';', 'PassaggiRT': []} for d, k in GTT['metro']])
    await route.fulfill(json=[{'Linea': l[0], 'Direzione': '', 'Passaggi': hm(4 + 13 * i) + ';' + hm(40 + i) + ';', 'PassaggiRT': [hm(4 + 13 * i)]} for i, l in enumerate(L[:2])])
OGGI = """() => { const R = document.querySelector('#fmRegia'), D = R && !R.hidden ? R : document.querySelector('#main'), n = x => Math.round(x * 10) / 10, r = e => { const x = e.getBoundingClientRect(); return { da: n(x.left), su: n(x.top), a: n(x.right), giu: n(x.bottom), alto: n(x.height), largo: n(x.width) }; };
  const righe = e => { if (!e) return 0; const g = document.createRange(); g.selectNodeContents(e); const y = []; [...g.getClientRects()].filter(q => q.width > 1).map(q => (q.top + q.bottom) / 2).sort((a, b) => a - b).forEach(v => { if (!y.length || v - y[y.length - 1] > 8) y.push(v); }); return y.length; };
  const v = D.querySelector('.vc-oggi'), t = e => e ? e.innerText.replace(/\\s+/g, ' ').trim() : '';
  return { barra: n(document.querySelector(R ? '#fmTab' : 'nav').getBoundingClientRect().top), vicine: v && Object.assign(r(v), { t: t(v), tasti: [...v.querySelectorAll('button:not(.vc-or)')].map(e => Object.assign(r(e), { t: t(e), ko: e.classList.contains('ko'), ok: e.classList.contains('ok') })),
      righe: [...v.querySelectorAll('.vc-or')].map(e => Object.assign(r(e), { t: t(e), n: righe(e.querySelector('.vc-ot')), cod: r(e.querySelector('.vc-cod')), pass: [...e.querySelectorAll('.vc-otm>span')].map(s => { const q = s.getBoundingClientRect(), o = e.querySelector('.vc-otm').getBoundingClientRect(); return [t(s), q.bottom <= o.bottom + 1 && q.right <= o.right + 1]; }), nome: Object.assign(r(e.querySelector('.vc-ot b')), { t: t(e.querySelector('.vc-ot b')) }) })) }),
    tile: [...D.querySelectorAll('.tile')].map(e => Object.assign(r(e), { tit: t(e.querySelector('h3')), titda: n(e.querySelector('h3').getBoundingClientRect().left), t: t(e), b: t(e.querySelector('b')), nb: righe(e.querySelector('b')), small: t(e.querySelector('small')), nsmall: righe(e.querySelector('small')), gr: t(e.querySelector('.gr')),
      vuoto: n(e.getBoundingClientRect().bottom - Math.max(...[...e.children].map(c => c.getBoundingClientRect().bottom))), doppio: e.classList.contains('tilew'), dentro: !!e.parentElement.closest('.tile') })) }; }"""
async def oggi(P, attesa=500):
    """Oggi aperta da capo"""
    await P.evaluate("() => { if (typeof apri === 'function') { apri('impostazioni'); apri('casa'); } else { document.querySelector('#fmTab [data-t=calendario]').click(); document.querySelector('#fmTab [data-t=oggi]').click(); } }"); await P.wait_for_timeout(attesa)
    await P.evaluate(TOGLI); return await P.evaluate(OGGI)
async def con_orari(P): atteso(await finche(P, "() => { const s = document.querySelector('.vc-oggi button.stato'); return !!s && s.classList.contains('ok') && document.querySelectorAll('.vc-oggi .vc-or').length === 3; }", ms=6000), 'gli orari arrivano da soli')
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b, nomi=LUNGHI); B, eB = await persona(b, R, 'b'); A, eA = await persona(b, R, 'a'); await allinea(R)
        for P in (R, B, A): await P.context.route(re.compile(r'https://(www\.gtt|gpa\.madbob|api\.open-meteo).*'), gtt_o); await P.context.set_geolocation(QUI1)
        await asyncio.gather(*[P.reload() for P in (R, B, A)]); await R.wait_for_timeout(1500); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        # un torneo tra qualche giorno e una cena più avanti, a cui una persona ha già detto sì
        await R.evaluate("""() => { const f = (g, h) => { const d = new Date(Date.now() + g * 864e5), p = x => String(x).padStart(2, '0'); return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()) + 'T' + h; }, ora = Date.now(), m = FM.mio();
          (m.cene = m.cene || []).push({ id: 'ev1', q: f(9, '17:15'), k: 'sport', n: 'Torneo di bocce con gli zii', per: 'tutti', da: 'r', t: ora, ts: ora }, { id: 'ev2', q: f(20, '20:30'), k: 'cena', per: 'tutti', da: 'r', t: ora, ts: ora }); FM.profilo({}); return FM.sync(); }""")
        await allinea(B); await B.evaluate("() => { FM.rispondiCena('ev2', 'si'); return FM.sync(); }"); await allinea(A, R)

        # 1. «Fermate vicine» sugli iPhone di famiglia (e, per Marco, sugli iPad)
        for nome, P, m in [('Marco', R, TELEFONI['telefono a']), ('Marco iPad', R, (834, 1210, 24, 20)), ('Marco iPad di traverso', R, (1210, 834, 24, 20)), ('telefono a', A, TELEFONI['telefono a']), ('telefono b', B, TELEFONI['telefono b']), ('telefono e', B, TELEFONI['telefono e'])]:
            await schermo(P, *m); await oggi(P); await con_orari(P); g = await P.evaluate(OGGI); v = g['vicine']; rr = v['righe']
            print(f"{nome:22} vicine {v['alto']} (righe {[x['alto'] for x in rr]}) · {v['t'][:150]}"); print('   ', [(x['tit'], x['alto'], x['small'] or x['b']) for x in g['tile'] if not x['dentro']], 'fine', max(x['giu'] for x in g['tile']), 'barra', g['barra'])
            atteso(len(rr) == 3 and all(x['n'] == 2 and 44 <= x['alto'] <= 58 for x in rr), f"{nome}: ogni fermata su due righe, comoda da toccare: {[(x['n'], x['alto']) for x in rr]}")
            atteso(v['alto'] <= 232, f"{nome}: il riquadro delle fermate è compatto: {v['alto']}")
            atteso(len({x['cod']['largo'] for x in rr}) == 1 and len({x['nome']['da'] for x in rr}) == 1, f"{nome}: numeri larghi uguali e nomi in colonna: {[(x['cod']['largo'], x['nome']['da']) for x in rr]}")
            atteso(len(re.findall(r'\d\d:\d\d', v['t'])) == 1 and v['t'].count('📍') == 1 and len(v['tasti']) == 1, f"{nome}: l'ora una volta sola e un tasto solo: {v['t'][:90]!r} {len(v['tasti'])}")
            atteso(v['tasti'][-1]['alto'] >= 44 and v['tasti'][-1]['giu'] <= rr[0]['su'] + 1, f"{nome}: il tasto sta in testa ed è comodo: {v['tasti']}")
            atteso(all(re.search(r'\d+ m|km', x['t']) and re.search(r'\d+′|ora', x['t']) for x in rr), f"{nome}: distanza e minuti in ogni riga: {[x['t'] for x in rr]}")
            pr = await P.evaluate(CHK); atteso(not pr, f'{nome}: impaginazione: {pr}')
            # i riquadri: alti quanto quello che dicono, titoli allineati, e su un iPhone tutto Oggi di Marco sta in una schermata
            fuori = [x for x in g['tile'] if not x['dentro']]; file = {}
            for x in fuori: file.setdefault(x['su'], []).append(x)
            atteso(all(min(x['vuoto'] for x in f) <= 16 for f in file.values()), f"{nome}: nessuna fila di riquadri è più alta di quello che contiene: {[[(x['tit'], x['alto'], x['vuoto']) for x in f] for f in file.values() if min(x['vuoto'] for x in f) > 16]}")
            atteso(len({x['titda'] for x in g['tile'] if x['da'] == min(y['da'] for y in fuori) or x['dentro']}) == 1, f"{nome}: i titoli dei riquadri a sinistra partono dallo stesso punto: {[(x['tit'], x['titda']) for x in g['tile']]}")
            cal = [x for x in g['tile'] if x['tit'] == '🗓️ Calendario'][-1]; atteso(re.match(r'(lun|mar|mer|gio|ven|sab|dom) \d+ [a-z]{3}, 17:15', cal['small']) and cal['nsmall'] == (2 if nome == 'telefono a' else 1), f"{nome}: la data dell'appuntamento è corta e sta su una riga: {cal['small']!r} ({cal['nsmall']})")
            if nome == 'Marco': atteso(max(x['giu'] for x in g['tile']) <= g['barra'], f"{nome}: tutta la pagina sta in una schermata: fine {max(x['giu'] for x in g['tile'])}, barra {g['barra']}")
        for nome, m in (('telefono a', TELEFONI['telefono a']), ('iPad', (834, 1210, 24, 20))): # un riquadro in meno: l'ultimo resta da solo
            await schermo(R, *m); await oggi(R); u = await R.evaluate("() => { document.querySelector('.oggi-griglia .tile').remove(); const l = [...document.querySelectorAll('.oggi-griglia .tile')].map(e => Math.round(e.getBoundingClientRect().width)); return [l.length, l[0], l[l.length - 1], Math.round(document.querySelector('.oggi-griglia').getBoundingClientRect().width)]; }")
            atteso(u[0] % 2 == 1 and (u[2] == u[3] if nome != 'iPad' else u[2] == u[1]), f"Marco, {nome}: l'ultimo riquadro da solo prende tutta la riga solo dove le colonne sono due: {u}")
        await schermo(R, *TELEFONI['telefono a']); cena = [x for x in (await oggi(R))['tile'] if x['tit'] == '🍝 Cena']; atteso(len(cena) == 1 and re.fullmatch(r'[a-z]{3} \d+ [a-z]{3}, 20:30', cena[0]['b']) and cena[0]['small'] == '1 presente', f'Marco: la cena, con la data corta: {cena}')
        # tre linee dal nome lungo: la riga non si allarga e i tre passaggi si vedono interi
        GTT['tre'] = True
        for nome, P, m in (('Marco', R, TELEFONI['telefono a']), ('telefono b', B, TELEFONI['telefono b']), ('telefono piccolo', B, (320, 568, 0, 0))):
            await schermo(P, *m); await P.evaluate("() => FM.orari.dimentica()"); await oggi(P); await P.evaluate("() => { const s = document.querySelectorAll('.vc-oggi button:not(.vc-or)'); s[s.length - 1].click(); }"); await finche(P, "() => /STAR 2/.test((document.querySelector('.vc-oggi .vc-otm>span') || {}).innerText || '')", ms=6000); g = await P.evaluate(OGGI); rr = g['vicine']['righe']; pr = await P.evaluate(CHK)
            atteso(all(len(x['pass']) == 3 and all(q[1] for q in x['pass']) for x in rr) and not pr and (nome == 'telefono piccolo' or all(x['alto'] <= 58 for x in rr)), f"{nome}: tre linee dal nome lungo, riga di due righe e passaggi interi: {[(x['alto'], x['pass']) for x in rr]} {pr}")
        GTT['tre'] = False
        for P in (R, B): await P.evaluate("() => FM.orari.dimentica()"); await oggi(P); await P.evaluate("() => { const s = document.querySelectorAll('.vc-oggi button:not(.vc-or)'); s[s.length - 1].click(); }"); await con_orari(P)
        # telefono piccolo, e col testo molto grande: niente esce di lato, nessun nome tagliato
        await schermo(B, 320, 568)
        for z in ('1', '1.25'):
            await B.evaluate("z => { document.body.style.zoom = z; }", z); await oggi(B); await con_orari(B); g = await B.evaluate(OGGI); pr = await B.evaluate(CHK); atteso(not pr and len({x['nome']['da'] for x in g['vicine']['righe']}) == 1, f'telefono piccolo, zoom {z}: {pr} {[x["nome"] for x in g["vicine"]["righe"]]}')
        await B.evaluate("() => { document.body.style.zoom = '1'; }"); await schermo(B, *TELEFONI['telefono b'])

        # il testo ingrandito dalle Impostazioni, e un capolinea dal nome lungo: la riga può diventare più alta, ma nessun passaggio sparisce
        async def passaggi(nome, P, dire, sotto=999):
            await P.evaluate("() => FM.orari.dimentica()"); await oggi(P); await P.evaluate("() => { const s = document.querySelectorAll('.vc-oggi button:not(.vc-or)'); s[s.length - 1].click(); }"); await con_orari(P); await P.wait_for_timeout(200); rr = (await P.evaluate(OGGI))['vicine']['righe']; pr = await P.evaluate(CHK)
            atteso(all(len(x['pass']) == 2 and all(q[1] for q in x['pass']) and x['alto'] <= sotto for x in rr) and not pr, f"{nome}, {dire}: i passaggi si vedono tutti: {[(x['alto'], x['pass']) for x in rr]} {pr}")
        GTT['metro'] = (('FERMI', 13), ('BENGASI', 12))
        for m in ('telefono b', 'telefono e', 'telefono a'):
            await schermo(B, *TELEFONI[m])
            for z in ('grande', 'molto grande'): await B.evaluate("t => { L.set('pref-prova', { testo: t }); applica(); }", z); await passaggi(m, B, f'testo {z}')
            await B.evaluate("() => { L.set('pref-prova', {}); applica(); }")
        GTT['metro'] = (('CASCINE VICA', 13), ('PORTA NUOVA', 12)); await schermo(B, *TELEFONI['telefono b']); await passaggi('telefono b', B, 'capolinea dal nome lungo'); await passaggi('Marco', R, 'capolinea dal nome lungo')
        GTT['metro'] = (('FERMI', 3), ('BENGASI', 5))
        for P in (R, B): await P.evaluate("() => FM.orari.dimentica()"); await oggi(P); await P.evaluate("() => { const s = document.querySelectorAll('.vc-oggi button:not(.vc-or)'); s[s.length - 1].click(); }"); await con_orari(P)

        # 2. niente parole ripetute, niente zeri giganti; quando c'è qualcosa di nuovo il numero si vede
        t = {x['tit']: x for x in (await oggi(R))['tile']}; print('Marco:', {k: x['t'] for k, x in t.items()})
        atteso(t['🛒 Lista della spesa']['small'] == 'lista vuota', f"la lista della spesa non ripete «Spesa»: {t['🛒 Lista della spesa']['small']!r}")
        atteso(not t['🧭 Regia']['gr'] and 'nessuna richiesta' in t['🧭 Regia']['t'] and '2 attivi oggi' in t['🧭 Regia']['t'], f"Regia senza richieste: niente zero gigante: {t['🧭 Regia']['t']!r}")
        r = await R.evaluate("() => { const f = g => { const d = new Date(); d.setDate(d.getDate() + g); const p = x => String(x).padStart(2, '0'); return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()) + 'T09:05'; }; return [0, 1, 2, -1].map(g => FM.quandoBreve(f(g))); }")
        atteso(r[:2] == ['oggi, 09:05', 'domani, 09:05'] and all(re.fullmatch(r'(lun|mar|mer|gio|ven|sab|dom) \d+ [a-z]{3}, 09:05', x) for x in r[2:]), f'date corte: oggi, domani, poi il giorno: {r}')
        await R.evaluate("() => { ['a', 'b'].forEach(k => FM.assegnaModuli(k, ['messaggi'])); return FM.sync(); }"); await allinea(B, A, R)
        for nome, P in (('Marco', R), ('telefono b', B)): m = [x for x in (await oggi(P))['tile'] if x['tit'] == '💬 Messaggi']; atteso(len(m) == 1 and not m[0]['gr'] and m[0]['small'] == 'nessuno nuovo', f'{nome}: nessun messaggio nuovo, niente zero gigante: {m}')
        await manda(B, 'Ciao a tutti', 'Ci vediamo sabato'); await B.evaluate("() => { FM.richiesta('Mi aggiungi il meteo?'); return FM.sync(); }"); await allinea(R, A); t = {x['tit']: x for x in (await oggi(R))['tile']}
        atteso(t['💬 Messaggi']['gr'] == '2' and '2 da leggere' in t['💬 Messaggi']['t'], f"due messaggi da leggere: il numero c'è: {t['💬 Messaggi']}"); atteso(t['🧭 Regia']['gr'] == '1' and '1 richiesta nuova' in t['🧭 Regia']['t'], f"una richiesta: il numero c'è: {t['🧭 Regia']['t']!r}")
        m = [x for x in (await oggi(A))['tile'] if x['tit'] == '💬 Messaggi'][0]; atteso(m['gr'] == '2' and '2 da leggere' in m['t'], f'telefono a: due messaggi da leggere: {m}')
        for v, x in (([{'id': 'v1', 'x': 'Latte', 't': 9e12}], '1 cosa da prendere'), ([], 'lista vuota')): r = await A.evaluate("v => { const m = Object.assign({}, FM.datiModulo('lista')); m.voci = v; FM.salvaModulo('lista', m); return FM.moduli.lista.riassunto(); }", v); atteso(r == x, f'la lista «Spesa» da sola, senza ripetere il nome: {r!r}')
        r = await A.evaluate("() => { const t = Date.now() + 9e6; FM.salvaModulo('lista', { voci: [], spunte: {}, tolte: {}, liste: { spesa: { n: 'Spesa', e: '🛒', via: true, t }, l1: { n: 'Natale', e: '🎄', nata: t, t } } }); return FM.moduli.lista.riassunto(); }"); atteso(r == '🎄 Natale: lista vuota', f'una lista con un altro nome lo dice: {r!r}')

        # 3. il riquadro delle fermate non salta quando arrivano gli orari: stessa altezza mentre li chiede e dopo
        GTT['via'] = asyncio.Event(); await A.reload(); await A.wait_for_timeout(1500); await A.evaluate(TOGLI); ok = await finche(A, "() => document.querySelectorAll('.vc-oggi .vc-or').length === 3", ms=6000); await A.wait_for_timeout(300); p = (await A.evaluate(OGGI))['vicine']
        atteso(ok and 'aggiorno' in p['t'] and all(x['n'] == 2 for x in p['righe']), f"mentre li chiede: «aggiorno…» e le linee di ogni fermata: {p and p['t']!r}")
        GTT['via'].set(); GTT['via'] = None; await con_orari(A); d = (await A.evaluate(OGGI))['vicine']; atteso(abs(p['alto'] - d['alto']) <= 1, f"arrivati gli orari il riquadro non cambia altezza: {p['alto']} → {d['alto']}")

        # 4. un tocco solo rifà posizione e orari; se la posizione non arriva restano le fermate di prima, con gli orari nuovi
        for nome, P in (('Marco', R), ('telefono b', B)):
            await P.evaluate("() => { const g = Object.getPrototypeOf(navigator.geolocation), v = g.getCurrentPosition; g.getCurrentPosition = function (a, b, o) { return v.call(this, a, b, Object.assign({}, o, { maximumAge: 0 })); }; }") # il browser riusa per mezzo minuto la posizione appena presa: qui il posto cambia subito
            await oggi(P); await con_orari(P); prima = await P.evaluate("() => VICINO.oggiCodici()"); await P.context.set_geolocation(QUI2); GTT['chieste'].clear(); await P.evaluate("() => { const s = document.querySelectorAll('.vc-oggi button:not(.vc-or)'); s[s.length - 1].click(); }")
            await finche(P, "p => VICINO.oggiCodici().join() !== p.join()", prima, 5000); await P.wait_for_timeout(200); await con_orari(P); dopo = await P.evaluate("() => VICINO.oggiCodici()"); v = (await P.evaluate(OGGI))['vicine']
            atteso(not set(prima) & set(dopo) and set(dopo) <= set(GTT['chieste']) and dopo[0] in v['t'], f'{nome}: un tocco e il riquadro mostra le fermate del posto nuovo, coi loro orari: {prima} → {dopo}, chieste {sorted(set(GTT["chieste"]))}')
            await P.context.clear_permissions(); await P.evaluate("() => { Object.getPrototypeOf(navigator.geolocation).getCurrentPosition = (ok, no) => setTimeout(() => no({ code: 3 }), 50); }"); GTT['chieste'].clear(); await P.evaluate("() => { const s = document.querySelectorAll('.vc-oggi button:not(.vc-or)'); s[s.length - 1].click(); }"); await P.wait_for_timeout(700); await con_orari(P)
            atteso(await P.evaluate("() => VICINO.oggiCodici()") == dopo and set(dopo) <= set(GTT['chieste']), f'{nome}: posizione non disponibile: restano le stesse fermate, con gli orari richiesti di nuovo: {sorted(set(GTT["chieste"]))}')
            # GTT non risponde: lo dice in testa, in rosso, senza coprire le linee; un tocco riprova
            GTT['giu'] = True; await P.evaluate("() => { const s = document.querySelectorAll('.vc-oggi button:not(.vc-or)'); s[s.length - 1].click(); }"); await finche(P, "() => !!document.querySelector('.vc-oggi button.stato.ko')", ms=6000); v = (await P.evaluate(OGGI))['vicine']; pr = await P.evaluate(CHK)
            atteso(v['tasti'][-1]['ko'] and re.search(r'GTT non risponde|manca la rete', v['tasti'][-1]['t'], re.I) and all(x['n'] == 2 for x in v['righe']) and v['alto'] <= 232 and not pr, f"{nome}: GTT non risponde, scritto in testa: {v['tasti']} {v['alto']} {pr}")
            await schermo(P, 320, 568); pr = await P.evaluate(CHK); v = (await P.evaluate(OGGI))['vicine']; atteso(not pr and v['tasti'][-1]['alto'] <= 48, f'{nome}: GTT non risponde, telefono piccolo: {v["tasti"]} {pr}'); await schermo(P, *TELEFONI['telefono a' if P is R else 'telefono b'])
            GTT['giu'] = False; await P.evaluate("() => { const s = document.querySelectorAll('.vc-oggi button:not(.vc-or)'); s[s.length - 1].click(); }"); await con_orari(P)
            atteso(await P.locator('.vc-oggi').get_by_role('button', name=re.compile(r'Orari aggiornati alle \d\d:\d\d.*Tocca')).count() == 1, f'{nome}: VoiceOver legge a che ora sono gli orari e che cosa fa il tasto')
            # la posizione è di un bel po' fa (app rimasta aperta): il riquadro lo dice, perché le fermate potrebbero non essere più quelle vicine
            atteso('Posizione delle' not in (await P.evaluate(OGGI))['vicine']['t'], f'{nome}: posizione appena presa: nessuna nota'); await P.evaluate("() => { const o = Date.now; Date.now = () => o() + 12 * 60000; }"); await oggi(P, 900); await con_orari(P); v = (await P.evaluate(OGGI))['vicine']; atteso(re.search(r'Posizione delle \d\d:\d\d', v['t']), f"{nome}: posizione di dodici minuti fa: lo dice: {v['t']!r}")

        # 5. si legge tutto, al chiaro e al buio
        for nome, P in (('Marco', R), ('telefono b', B)):
            for tema in ('light', 'dark'):
                await P.emulate_media(color_scheme=tema); await oggi(P, 700); mis, male = await leggibile(P, radici=('.vc-oggi', '.oggi-griglia, .griglia-oggi')); atteso(mis >= 14 and not male, f'{nome} {tema}: ogni scritta si legge (misurate {mis}): {male[:5]}')
        print('errori', [e for e in eR + eB + eA if 'fetch' not in e]); await b.close()
asyncio.run(main())
