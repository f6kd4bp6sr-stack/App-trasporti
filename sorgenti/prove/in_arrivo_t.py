import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'arrivo.py'), encoding='utf-8').read())
"""«In arrivo» in cima a Oggi (29/12/2026), lo stesso riquadro nelle app di tutti e in quella di Marco: qui il turno di oggi o di domani, gli inviti senza la mia risposta
(con i tre tasti) e i sondaggi aperti senza il mio voto. Se non c'è niente il riquadro non c'è. Date, tre righe, novità e schermi: in_arrivo_date_t."""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); E, eE = await persona(b, R, 'e'); C, eC = await persona(b, R, 'c')
        for P in (R, E, C): await schermo(P, *TELEFONI['telefono a'])
        # ---- niente di vicino: il riquadro non c'è ----
        for nome, P in (('Marco', R), ('E', E)): g = await oggi(P); atteso(g and g['alto'] == 0 and not g['righe'], f"{nome}: senza niente di vicino il riquadro non occupa spazio: {g}")

        # ---- il turno di oggi o di domani ----
        await moduli(R, 'e', 'turni'); await allinea(E)
        for che, turni, vuole in (('oggi al lavoro', {0: L('08:00', '16:00'), 1: {'tipo': 'riposo'}}, ['Oggi: turno 08:00–16:00', 'domani: riposo']), ('solo domani', {1: L('06:00', '14:00')}, ['Domani: turno 06:00–14:00']), ('turno già finito', {0: L('05:00', '08:30'), 1: L('14:00', '22:00')}, ['Domani: turno 14:00–22:00']),
                                  ('notte che finisce domani', {0: L('22:00', '06:00')}, ['Oggi: turno 22:00–06:00']), ('turno spezzato, il primo pezzo finito', {0: {**L('06:00', '08:00'), 'da2': '15:00', 'a2': '19:00'}}, ['Oggi: turno 06:00–08:00 e 15:00–19:00']), ('riposo e ferie', {0: {'tipo': 'riposo'}, 1: {'tipo': 'ferie'}}, None), ('dopodomani', {2: L('08:00', '16:00')}, None)):
            await E.evaluate(TURNI, GIORNI(turni)); g = await oggi(E, 250); r = ' '.join(g['righe']); atteso(len(g['righe']) == (1 if vuole else 0) and all(v in r for v in vuole or []), f"turno, {che}: {g['righe']}")
        await E.evaluate(TURNI, GIORNI({0: L('08:00', '16:00')})); await oggi(E); await E.click('#fmArr .arr-r button'); await E.wait_for_timeout(700); atteso(await E.evaluate("pagina === 'mio' && FM.sezioneAperta() === 'turni'"), 'toccando il turno si aprono i Turni')
        await R.evaluate(TURNI, GIORNI({1: L('08:00', '16:00')})); g = await oggi(R); atteso(len(g['righe']) == 1 and 'Domani: turno 08:00–16:00' in g['righe'][0], f"Marco: il suo turno: {g['righe']}")
        for quando in ('la prima volta', 'dopo aver guardato quelli di E'):
            await oggi(R); await R.click('#fmArr .arr-r button'); await R.wait_for_timeout(900); d = await R.evaluate("() => [document.querySelector('#fmTit').textContent, FM.moduli.turni.chiScelto(), /Sola lettura/.test(document.querySelector('#fmRegia').innerText)]"); atteso(d == ['Turni', 'r', False], f"Marco, {quando}: toccandolo si aprono i suoi turni, non quelli di un altro: {d}")
            await R.evaluate("document.querySelector('#fmRegia [data-chi=e]').click()"); await R.wait_for_timeout(300)
        await R.evaluate(TURNI, GIORNI({})); await E.evaluate(TURNI, GIORNI({}))

        # ---- gli inviti: tutti quelli dei prossimi 14 giorni, con i tre tasti e in un posto solo ----
        vicina = await R.evaluate(CENA, [5, '20:00', {'d': 'da <img src=x onerror=window._x=1>noi'}]); lontana = await R.evaluate(CENA, [20, '20:30', {'n': 'Cena lontana'}]); mia = await E.evaluate(CENA, [6, '20:00', {'n': 'Cena mia'}]); await allinea(R, E, R)
        g = await oggi(E); r = ' '.join(g['righe']); atteso(len(g['righe']) == 1 and 'Cena di famiglia' in r and 'lun 4 gen, 20:00' in r and 'da <img src=x' in r and 'Cena lontana' not in r and 'Cena mia' not in r and not await E.evaluate('window._x'), f"l'invite di lunedì è in cima, quello tra venti giorni e il proprio no: {g['righe']}")
        posti = "id => [...document.querySelectorAll('[data-prs=si]')].filter(x => x.dataset.c === id && x.offsetHeight).length"
        atteso(await E.evaluate(posti, vicina) == 1 and await E.evaluate(posti, lontana) == 0 and 'Cena lontana' in await E.inner_text('.griglia-oggi'), 'i tre tasti stanno in un posto solo; l\'invito lontano resta una riga nel Calendario')
        await E.evaluate(TURNI, GIORNI({1: L('08:00', '16:00')})); g = await oggi(E); atteso(len(g['righe']) == 2 and 'Domani: turno' in g['righe'][0] and 'Cena di famiglia' in g['righe'][1], f"la cosa più vicina sta sopra: il turno di domani, poi l'invito di lunedì: {g['righe']}"); await E.evaluate(TURNI, GIORNI({}))
        g = await oggi(R); atteso([x for x in g['righe'] if 'Cena mia' in x] and not [x for x in g['righe'] if 'da <img' in x], f"Marco vede l'invito di E, non i propri: {g['righe']}")
        await E.click(f'#fmArr [data-prs=forse][data-c="{vicina}"]'); await E.wait_for_timeout(500); g = await E.evaluate(ARR); atteso(g['righe'] == [] and await E.evaluate("id => FM.mio().rsvp[id].s", vicina) == 'forse', f"risposto: la riga sparisce e la risposta è salvata: {g['righe']}")
        await R.evaluate("() => FM.eventi().forEach(x => FM.rispondiCena(x.id, 'si'))"); await allinea(R)
        # un doppio tocco risponde a un invito solo, anche se sotto il dito arriva subito quello dopo
        for chi, P, Q in (('E', E, R), ('Marco', R, E)):
            due = [await Q.evaluate(CENA, [g, '20:00', {'n': n}]) for g, n in ((7, 'Cena uno'), (8, 'Cena due'))]; await allinea(Q, P); g = await oggi(P); atteso(len(g['righe']) == 2 and 'Cena uno' in g['righe'][0], f"{chi}: due inviti: {g['righe']}")
            await due_tocchi(P, '#fmArr [data-prs=no]'); d = await P.evaluate("ids => ids.map(i => ((FM.mio().rsvp || {})[i] || {}).s || '')", due); atteso(d == ['no', ''], f"{chi}: un doppio tocco sul primo invito non risponde anche al secondo: {d}")
            await P.wait_for_timeout(300); await P.locator('#fmArr [data-prs=si]').first.click(); await P.wait_for_timeout(300); d = await P.evaluate("ids => ids.map(i => ((FM.mio().rsvp || {})[i] || {}).s || '')", due); atteso(d == ['no', 'si'], f"{chi}: dopo un momento si risponde anche all'altro: {d}")
        doma = await E.evaluate(CENA, [1, '21:00', {'n': 'Cena di domani, mia'}]); g = await oggi(E); atteso(len(g['righe']) == 1 and 'domani, 21:00' in g['righe'][0], f"la propria cena, il giorno prima, chiede ancora la risposta: {g['righe']}"); await E.evaluate("id => FM.rispondiCena(id, 'si')", doma)

        # ---- i sondaggi: solo con i Messaggi, solo quelli in cui si può ancora votare; un tocco porta al sondaggio ----
        await moduli(R, 'c', 'messaggi'); await R.evaluate("() => { FM.setVista('marco'); FM.sondaggio('Pizza <b>o</b> pasta?', ['Pizza', 'Pasta']); }"); await scrive(R, [['vecchio0', 60, 'Un messaggio di prima']] + [[f'dopo{k}', 0, f'Un messaggio dopo il sondaggio, numero {k}'] for k in range(40)])
        await R.evaluate("() => { const m = FM.mio().msgs; m.push({ id: 'scaduto', t: Date.now() - 8 * 864e5, a: 'tutti', x: 'x', sd: { q: 'Quale film?', o: ['Uno', 'Due'] } }); m.sort((a, b) => a.t - b.t); FM.profilo({}); return FM.sync(); }"); await allinea(E, C)
        g = await oggi(E); atteso(not any('Pizza' in x for x in g['righe']), f"E non ha i Messaggi: niente sondaggio: {g['righe']}")
        await C.evaluate("() => FM.eventi().forEach(x => FM.rispondiCena(x.id, 'si'))"); g = await oggi(C); atteso(len(g['righe']) == 1 and 'Pizza <b>o</b> pasta?' in g['righe'][0] and 'film' not in g['righe'][0], f"C: il sondaggio aperto, non quello scaduto: {g['righe']}")
        await C.click('#fmArr .arr-r button'); await C.wait_for_timeout(900); d = await C.evaluate(DOVE, 'Pizza <b>o</b> pasta?'); atteso(await C.evaluate('pagina') == 'messaggi' and bene(d), f'un tocco apre la chat proprio sul sondaggio, anche con quaranta messaggi dopo: {d}')
        await C.evaluate("() => { const m = FM.messaggi().find(x => x.sd && /Pizza/.test(x.sd.q)); FM.vota(m.id, 0); }"); g = await oggi(C); atteso(g['righe'] == [], f"votato: sparisce: {g['righe']}")
        await R.evaluate("() => { FM.sondaggio('Mare o monti?', ['Mare', 'Monti']); FM.sondaggio('Sabato o domenica?', ['Sabato', 'Domenica']); return FM.sync(); }"); await allinea(C); g = await oggi(C); atteso(len(g['righe']) == 1 and '2 sondaggi' in g['righe'][0], f"due sondaggi: una riga sola: {g['righe']}")
        await R.evaluate("() => FM.eventi().forEach(x => FM.rispondiCena(x.id, 'si'))"); g = await oggi(R); atteso(len(g['righe']) == 1 and '3 sondaggi' in g['righe'][0], f"Marco: i suoi tre sondaggi senza il suo voto: {g['righe']}")
        await R.evaluate("() => FM.decidi(FM.messaggi().find(x => x.sd && /Mare/.test(x.sd.q)).id, 0)"); g = await oggi(R); atteso(len(g['righe']) == 1 and '2 sondaggi' in g['righe'][0] and 'Mare' not in g['righe'][0], f"deciso: non si può più votare e sparisce anche a chi non aveva votato: {g['righe']}")
        await R.evaluate("() => FM.messaggi().filter(x => x.sd).forEach(x => FM.vota(x.id, 0))"); await C.evaluate("() => FM.messaggi().filter(x => x.sd).forEach(x => FM.vota(x.id, 0))")

        # senza rifare la pagina: finito il turno (l'app torna in primo piano due ore dopo) la riga se ne va da sola
        await E.evaluate(TURNI, GIORNI({0: L('08:00', '16:00')})); g = await oggi(E); atteso(any('Oggi: turno' in x for x in g['righe']), f"il turno di oggi c'è: {g['righe']}")
        await E.evaluate("() => { const D = Date; window.Date = class extends D { constructor(...a) { a.length ? super(...a) : super(D.now() + 8 * 36e5); } static now() { return D.now() + 8 * 36e5; } }; document.dispatchEvent(new Event('visibilitychange')); }"); await E.wait_for_timeout(400)
        g = await E.evaluate(ARR); atteso(not any('turno' in x for x in g['righe']), f"passate otto ore, il turno finito sparisce da solo: {g['righe']}")
        print('errori', eR + eE + eC); atteso(not (eR + eE + eC), 'nessun errore di pagina'); await b.close()
asyncio.run(main())
