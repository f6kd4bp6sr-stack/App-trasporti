import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'arrivo.py'), encoding='utf-8').read())
"""«In arrivo» in cima a Oggi (29/12/2026): le novità di Semestre, Ingegneria e Caluso non ancora viste, solo per chi ha quei moduli (Marco se qualcuno li ha). La riga sparisce
quando si guardano, e il segno resta su quel telefono. Il tempo va solo avanti."""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); E, eE = await persona(b, R, 'e'); C, eC = await persona(b, R, 'c')
        for P in (R, E, C): await schermo(P, *TELEFONI['telefono a'])
        await moduli(R, 'c', 'semestre', 'ingegneria'); await allinea(C, E)
        # ---- le novità: una riga che sparisce quando si guardano, su quel telefono ----
        FILE['v'] = {'semestre': [NUOVA, {**NUOVA, 'd': '2026-12-12', 't': 'Vecchia'}, {**NUOVA, 't': 'Senza fonte', 'u': 'javascript:alert(1)'}], 'caluso': [{**NUOVA, 't': 'Sciopero'}], 'ingegneria': []}
        gc, ge, gr = await il_giorno('[2026,11,30,10,0,0]', C, E, R); atteso(gc['novita'] == ['Semestre: 1 novità'] and gr['novita'] == ['Semestre: 1 novità'] and not ge['novita'], f"una novità sola (non la vecchia, non quella senza fonte, non quelle di chi non ha il modulo): {gc['novita']} {gr['novita']} {ge['novita']}")
        await C.evaluate("apriAmpliamento('mio','semestre')"); await C.wait_for_timeout(700); g = await oggi(C); atteso(g['novita'] == ['Semestre: 1 novità'], f"aprire la pagina senza arrivare alle novità non le segna viste: {g['novita']}")
        for nome, P in (('C', C), ('Marco', R)):
            await P.click('#fmArr [data-nv=semestre]'); await P.wait_for_timeout(1300); d = await P.evaluate(SU, '#nv-semestre'); atteso(bool(d) and d[0] >= -2 and d[1] >= 200, f"{nome}: un tocco porta alla scheda Novità, sotto la testata: {d}")
            g = await oggi(P); atteso(g['novita'] == [], f"{nome}: guardate, la riga sparisce: {g['novita']}")
            if P is C: atteso((await R.evaluate(ARR))['novita'] == ['Semestre: 1 novità'], 'sul telefono di Marco ci sono ancora')
        gc, = await il_giorno('[2026,11,31,9,0,0]', C); atteso(gc['novita'] == [], f"riaprendo l'app non tornano: {gc['novita']}")
        FILE['v']['semestre'].insert(0, {**NUOVA, 'd': '2026-12-31', 't': 'Orari dei treni'}); gc, = await il_giorno('[2026,11,31,10,0,0]', C); atteso(gc['novita'] == ['Semestre: 1 novità'], f"ne arriva un'altra: {gc['novita']}")
        await C.evaluate("apriAmpliamento('mio','semestre')"); await C.wait_for_timeout(700); await C.evaluate("document.querySelector('#nv-semestre').scrollIntoView({ block: 'center' })"); await C.wait_for_timeout(500); g = await oggi(C); atteso(g['novita'] == [], f"anche arrivandoci scorrendo: {g['novita']}")

        # con tanti avvisi in cima alla scheda e lo schermo più piccolo si arriva lo stesso sulla novità, tutta intera, e la riga sparisce
        FILE['v']['semestre'].insert(0, {**NUOVA, 'd': '2026-12-31', 't': 'Bando ' + 'di ammissione ' * 14, 'x': 'Le regole. ' * 40}); FILE['mute'] = {'semestre': [{'f': f'Ente numero {n}', 'u': 'https://example.org/', 'da': '2026-12-20'} for n in range(6)]}
        await schermo(C, 320, 568, 20, 0); gc, = await il_giorno('[2026,11,31,11,0,0]', C); await C.click('#fmArr [data-nv=semestre]'); await C.wait_for_timeout(1300); d = await C.evaluate(SU, '#nv-semestre [data-nuova]'); g = await oggi(C)
        atteso(gc['novita'] == ['Semestre: 1 novità'] and d[0] >= -2 and d[1] >= 300 and g['novita'] == [], f"con sei avvisi sopra, su uno schermo piccolo: la novità è a {d} e poi {g['novita']}"); FILE['mute'] = {}; await schermo(C, *TELEFONI['telefono a'])
        # con tante novità insieme si vedono tutte, prima che la riga sparisca; le vecchie restano dietro «Altre novità»
        FILE['v']['semestre'] = [{**NUOVA, 'd': '2027-01-02', 't': f'Avviso numero {n}'} for n in range(5)] + [{**NUOVA, 'd': '2026-12-12', 't': 'Vecchia'}]; gc, = await il_giorno('[2027,0,3,9,0,0]', C); await C.click('#fmArr [data-nv=semestre]'); await C.wait_for_timeout(1300)
        d = await C.evaluate("() => [[...document.querySelectorAll('#nv-semestre [data-nuova]')].filter(x => !x.closest('details:not([open])')).length, document.querySelector('#nv-semestre summary').textContent]"); g = await oggi(C); atteso(gc['novita'] == ['Semestre: 5 novità'] and d == [5, 'Altre novità (1)'] and g['novita'] == [], f"cinque novità: si vedono tutte e poi la riga sparisce: {gc['novita']} {d} {g['novita']}")
        # ---- lo stesso tocco per Caluso e Ingegneria, nelle app di chi li ha e in quella di Marco ----
        FILE['v'] = {'ingegneria': [{**NUOVA, 'd': '2027-01-02', 't': 'Date del TOLC'}], 'caluso': [{**NUOVA, 'd': '2027-01-02', 't': 'Sciopero'}]}; await moduli(R, 'e', 'caluso'); await allinea(E)
        for (nome, P, sue), g in zip((('E', E, ['Caluso']), ('C', C, ['Ingegneria']), ('Marco', R, ['Caluso', 'Ingegneria'])), await il_giorno('[2027,0,3,10,0,0]', E, C, R)):
            atteso(g['novita'] == [f'{s}: 1 novità' for s in sue], f"{nome}: una novità per {sue}: {g['novita']}")
            for s in sue:
                await P.click(f'#fmArr [data-nv={s.lower()}]'); await P.wait_for_timeout(1300); d = await P.evaluate(SU, f'#nv-{s.lower()} [data-nuova]'); atteso(bool(d) and d[0] >= -2 and d[1] >= 90, f"{nome}: un tocco porta alla novità di {s}: {d}"); g = await oggi(P); atteso(f'{s}: 1 novità' not in g['novita'], f"{nome}: guardata, la riga di {s} sparisce: {g['novita']}")
        FILE['v'] = {'semestre': [{**NUOVA, 'd': '2026-12-31', 't': 'Orari dei treni'}]}
        gc, = await il_giorno('[2027,0,19,9,0,0]', C); atteso(gc['novita'] == [], f"dopo una settimana non sono più novità: {gc['novita']}")
        FILE['v']['semestre'].insert(0, {**NUOVA, 'd': '2027-01-18', 't': 'Graduatoria'}); await il_giorno('[2027,0,19,9,30,0]', C); await C.click('#fmArr [data-nv=semestre]'); await C.wait_for_timeout(1300)
        v = await C.evaluate("JSON.parse(localStorage.getItem('fm-novita-viste'))"); atteso(v['semestre'] == ['2027-01-18|Graduatoria'], f"si ricordano solo quelle dell'ultima settimana: {v}")

        # ---- senza il file delle novità, e senza rete: il resto c'è lo stesso, senza errori ----
        FILE['v'] = None; await C.evaluate("localStorage.removeItem('fm-novita-v1')"); prima = FILE['chieste']; await il_giorno('[2027,0,19,10,0,0]', C); g = await oggi(C); atteso(g['novita'] == [] and len(g['righe']) == 1, f"senza il file delle novità le date restano: {g}")
        for _ in range(4): await oggi(C, 200)
        atteso(1 <= FILE['chieste'] - prima <= 4, f"il file che manca non si chiede a ogni ridisegno: {FILE['chieste'] - prima}")
        await il_giorno('[2027,0,19,10,0,0]', R); n = FILE['chieste']; q = [] # nell'app di Marco lo chiede solo «In arrivo»; nelle altre anche i moduli, all'apertura
        for minuti in (4, 4, 4): await R.evaluate("m => { const D = Date; window.Date = class extends D { constructor(...a) { a.length ? super(...a) : super(D.now() + m * 6e4); } static now() { return D.now() + m * 6e4; } }; document.dispatchEvent(new Event('visibilitychange')); }", minuti); await R.wait_for_timeout(400); q.append(FILE['chieste'] - n)
        atteso(q == [0, 0, 1], f"e restando in Oggi si richiede dopo dieci minuti, non a ogni minuto: dopo 4, 8 e 12 minuti {q}")
        print('errori', eR + eE + eC); atteso(not (eR + eE + eC), 'nessun errore di pagina'); await b.close()
asyncio.run(main())
