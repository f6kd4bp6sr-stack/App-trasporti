"""Campanello · dove si legge un invito (2/1/2027), nelle app di famiglia e in quella di Marco. Avvisi veri del browser, GitHub che ci mette più di un secondo.
- una cena spostata dopo la risposta si legge in Oggi: quando è adesso e che cosa si era detto, senza i tre tasti; un tocco porta al Calendario, dove si risponde di nuovo;
- più lontana di due settimane Oggi non la elenca: lo dice il riquadro «Calendario», che dice anche degli inviti lontani a cui non si è ancora risposto;
- toccato l'avviso di un invito lontano si apre il Calendario, di uno vicino Oggi, con tutte le righe aperte: anche se l'app non ha ancora riletto lo spazio di famiglia, e anche se un altro invito aspettava già."""
import os, asyncio
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
NUOVO = "async ([g, o, altro]) => { const d = new Date(Date.now() + g * 864e5), e = FM.nuovoEvento(Object.assign({ k: 'cena', q: FM.iso(d) + 'T' + o }, altro)); await FM.sync(); return e.id; }"
CAMBIA = "([k, g, altro]) => { const d = new Date(Date.now() + g * 864e5), x = FM.mio().cene.find(x => x.id === k); FM.modificaEvento(k, Object.assign({}, x, { q: FM.iso(d) + 'T21:00' }, altro)); return FM.sync(); }"
TUTTI_SI = "() => { FM.invitiAperti().forEach(x => FM.rispondiCena(x.id, 'si')); return FM.sync(); }"
RIGHE = "() => [...document.querySelectorAll('#fmArr .arr-r')].map(r => r.innerText.replace(/\\s+/g, ' ').trim())"
TASTI = "k => [...document.querySelectorAll('[data-prs]')].filter(b => b.dataset.c === k && b.offsetHeight).length"
RIQUADRO = "() => { const t = [...document.querySelectorAll('.tile[data-go=calendario]')].find(x => x.offsetHeight && x.innerText.includes('🗓️')), z = t && (t.closest('.tilew') || t); return z ? [z.innerText.replace(/\\s+/g, ' ').trim(), z.classList.contains('nuovo')] : null; }"
BREVE = "g => { const d = new Date(Date.now() + g * 864e5); return FM.quandoBreve(FM.iso(d) + 'T21:00'); }"
VEDE = "x => [...document.querySelectorAll('main *, #fmRegia *')].filter(y => !y.children.length && y.textContent.includes(x)).map(y => y.getBoundingClientRect()).some(r => r.height > 0 && r.top > 0 && r.left >= 0 && r.right <= innerWidth)"
DOV = "() => typeof pagina === 'string' ? pagina.replace('casa', 'oggi') : FM_TAB()"
NUMERO_APP = "() => window._pal.length ? window._pal[window._pal.length - 1] : null"
async def oggi(P):
    await P.evaluate("() => { if (typeof apri === 'function') { apri('imp'); apri('casa'); } else { document.querySelector('#fmTab [data-t=calendario]').click(); document.querySelector('#fmTab [data-t=oggi]').click(); } }"); await P.wait_for_timeout(350); await P.evaluate(TOGLI); return await P.evaluate(RIGHE)
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium'); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await schermo(P, 402, 874, 62, 34); await altrove(P)
        await collega(b, R); await allinea(B, C)
        for P in (B, C, R): await attiva(P)
        await allinea(R, B, C, R); T = await Telefono().prepara(B, 'family/b/'); M = await Telefono().prepara(R, 'muoviti/'); await suonate(); lento = {'s': 0}; DUE = (('B', B, T), ('Marco', R, M))
        async def piano(route): await asyncio.sleep(lento['s']); await route.fallback()
        for P in (B, R): await P.context.route('https://api.github.com/**', piano)
        async def toccato(dopo):
            """app chiuse; C fa qualcosa (dopo), arriva l'avviso, lo si tocca e l'app si apre mentre GitHub è lento. Torna dove si trova ognuno prima e dopo che l'app ha riletto lo spazio"""
            await T.chiudi(); await M.chiudi(); await allinea(C); await suonate(); await dopo(); await C.wait_for_timeout(500); arrivate = await suonate(T.Q, M.Q); esce = []; lento['s'] = 1.5
            for (chi, P, X), sue in zip(DUE, arrivate): await X.consegna(*sue); await X.tocca()
            await asyncio.gather(T.apri(), M.apri()); prima = [await P.evaluate(DOV) for _, P, _ in DUE]
            for _, P, _ in DUE: await finche(P, "() => FM.stato.fase === 'ok'", None, 9000)
            lento['s'] = 0; await allinea(B, R); await B.wait_for_timeout(400); return arrivate, prima, [await P.evaluate(DOV) for _, P, _ in DUE]

        # 1. una cena a cui si era detto «Ci sono» cambia giorno: aprendo l'app dall'icona Oggi lo dice, senza chiedere di nuovo la risposta. Dal Calendario, dove porta il tocco, si risponde e la riga se ne va
        alfa = await C.evaluate(NUOVO, [5, '20:00', {'n': 'Cena alfa', 'd': 'da noi', 'per': 'tutti'}]); await C.evaluate(NUOVO, [2, '18:00', {'n': 'Riunione', 'k': 'impegno', 'per': 'tutti'}]); await allinea(B, R)
        for _, P, _ in DUE: await P.evaluate(TUTTI_SI)
        await allinea(C, B, R); atteso([await oggi(P) for _, P, _ in DUE] == [[], []], 'risposto: niente in arrivo'); await C.evaluate(CAMBIA, [alfa, 8, {}]); await allinea(B, R)
        for chi, P, X in DUE:
            g, q = await oggi(P), await P.evaluate(BREVE, 8); atteso(len(g) == 1 and g[0].startswith('🍝 Cena alfa') and f'✏️ invito cambiato · {q} · avevi detto «Ci sono» · da noi' in g[0] and await P.evaluate(TASTI, alfa) == 0, f'{chi}: cena spostata, in Oggi: {g}')
            await P.evaluate("() => { if (typeof apri === 'function') apri('calendario'); else document.querySelector('#fmTab [data-t=calendario]').click(); document.querySelector('[data-g].oggi').click(); }"); await oggi(P); await P.locator('#fmArr .arr-b').first.click(); await P.wait_for_timeout(400)
            atteso(await P.evaluate(DOV) == 'calendario' and await finche(P, "k => [...document.querySelectorAll('[data-rs=si]')].some(b => b.dataset.c === k && b.offsetHeight)", alfa) and await P.evaluate("k => (document.querySelector('[data-g].sel') || { dataset: {} }).dataset.g === FM.eventi().find(x => x.id === k).q.slice(0, 10)", alfa), f'{chi}: un tocco porta al suo giorno nel Calendario'); await P.locator(f'[data-rs=si][data-c="{alfa}"]').first.click(); await P.wait_for_timeout(400)
            atteso(await oggi(P) == [], f'{chi}: risposto di nuovo, la riga se ne va: {await P.evaluate(RIGHE)}')
        atteso(await B.evaluate(NUMERO_APP) == 0, f'e il numero va a zero: {await B.evaluate(NUMERO_APP)}')
        # un'altra risposta, e cambiato solo il luogo: si dice lo stesso
        await B.evaluate("k => { FM.rispondiCena(k, 'forse'); return FM.sync(); }", alfa); await allinea(C); await C.evaluate(CAMBIA, [alfa, 8, {'d': 'in trattoria'}]); await allinea(B); g = await oggi(B); atteso(len(g) == 1 and 'in trattoria' in g[0] and 'avevi detto «Forse»' in g[0], f'cambiato il luogo: {g}')

        # 2. spostata più in là di due settimane: «In arrivo» resta corto, e a dirlo è il riquadro «Calendario»
        for _, P, _ in DUE: await allinea(P); await P.evaluate(TUTTI_SI)
        await allinea(C); await C.evaluate(CAMBIA, [alfa, 30, {}]); await allinea(B, R)
        for chi, P, X in DUE:
            g, r, q = await oggi(P), await P.evaluate(RIQUADRO), await P.evaluate(BREVE, 30); atteso(g == [] and r and 'Riunione' in r[0] and f'✏️ Cambiato: Cena alfa, {q}' in r[0] and r[1], f'{chi}: spostata lontano: {g} {r}')
        # se è l'appuntamento più vicino lo dice accanto alla data
        solo = await C.evaluate("() => { const x = FM.mio().cene.find(x => x.n === 'Riunione'); FM.mio().via = (FM.mio().via || []).concat([x.id]); FM.mio().cene = FM.mio().cene.filter(y => y !== x); FM.profilo({}); return FM.sync(); }"); await allinea(B, R)
        for chi, P, X in DUE:
            await oggi(P); r, q = await P.evaluate(RIQUADRO), await P.evaluate(BREVE, 30); atteso(r and f'Cena alfa {q} · cambiato' in r[0] and '✏️' not in r[0] and r[1] and await P.evaluate(TASTI, alfa) == 0, f'{chi}: il più vicino, cambiato: {r}')

        # 3. un invito lontano: l'avviso toccato apre il Calendario, prima ancora che l'app sappia dell'invito. In Oggi lo dice il riquadro
        for _, P, _ in DUE: await P.evaluate(TUTTI_SI)
        async def lontano(): await C.evaluate(NUOVO, [40, '21:00', {'n': 'Festa lontana', 'k': 'festa', 'per': 'tutti'}])
        arrivate, prima, dopo = await toccato(lontano); atteso([x[-1].get('e') for x in arrivate] == ['nfl', 'nfl'] and prima == dopo == ['calendario', 'calendario'], f'invito lontano toccato: {[x[-1].get("e") for x in arrivate]} {prima} → {dopo}')
        for chi, P, X in DUE:
            atteso(await finche(P, VEDE, 'Festa lontana'), f'{chi}: la festa lontana si legge nel Calendario'); await oggi(P); r, q = await P.evaluate(RIQUADRO), await P.evaluate(BREVE, 40); atteso(r and f'📩 Da rispondere: Festa lontana, {q}' in r[0] and r[1], f'{chi}: e in Oggi la dice il riquadro: {r}')

        # 4. un invito vicino, mentre quello lontano aspetta ancora: Oggi, con tutte le righe aperte (qui sono più di tre)
        for g in (3, 4, 5): await C.evaluate(NUOVO, [g, '20:00', {'n': f'Cena tra {g} giorni', 'per': 'tutti'}])
        await allinea(B, R)
        for chi, P, X in DUE: g = await oggi(P); atteso(len(g) == 3, f'{chi}: tre inviti vicini: {g}')
        async def vicino(): await C.evaluate(NUOVO, [6, '20:00', {'n': 'Cena nuova', 'per': 'tutti'}])
        arrivate, prima, dopo = await toccato(vicino); atteso([x[-1].get('e') for x in arrivate] == ['nc', 'nc'] and prima == dopo == ['oggi', 'oggi'], f'invito vicino toccato: {[x[-1].get("e") for x in arrivate]} {prima} → {dopo}')
        for chi, P, X in DUE: g = await P.evaluate(RIGHE); atteso(len(g) == 4 and 'Cena nuova' in g[3] and not await P.evaluate("() => !!document.querySelector('[data-arr=altre]')"), f'{chi}: la cena nuova si legge, senza toccare «Altre»: {g}')
        g = await oggi(B); atteso(len(g) == 3, f'riaperta Oggi per conto suo torna corta: {g}')
        # spostato: sempre il Calendario, anche se vicino
        async def spostato(): await C.evaluate(CAMBIA, [alfa, 7, {}])
        arrivate, prima, dopo = await toccato(spostato); atteso([x[-1].get('e') for x in arrivate] == ['sc', 'sc'] and prima == dopo == ['calendario', 'calendario'], f'spostato, toccato: {prima} → {dopo}')
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
