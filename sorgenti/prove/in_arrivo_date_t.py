import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'arrivo.py'), encoding='utf-8').read())
"""«In arrivo» in cima a Oggi (29/12/2026): la prossima data di Semestre e Ingegneria, solo per chi ha quei moduli (Marco se qualcuno li ha). Il tempo va solo avanti.
Turno, inviti e sondaggi: in_arrivo_t; novità: in_arrivo_novita_t; tre righe e schermi: in_arrivo_schermi_t."""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); E, eE = await persona(b, R, 'e'); C, eC = await persona(b, R, 'c')
        for P in (R, E, C): await schermo(P, *TELEFONI['telefono a'])
        # ---- solo a chi ha il modulo; Marco vede le date se qualcuno lo ha ----
        g = await oggi(R); atteso(g['alto'] == 0, f"Marco: nessuno ha quei moduli, niente date: {g['righe']}")
        await moduli(R, 'c', 'semestre', 'ingegneria'); await allinea(C, E)
        async def date(ora, sem, ing, pp=(C, E, R)):
            G = await il_giorno(ora, *pp) if ora else [await oggi(P, 900) for P in pp]
            for P, g in zip(pp, G):
                nome = {C: 'C', E: 'E', R: 'Marco'}[P]; s, i = [x for x in g['righe'] if 'Semestre' in x], [x for x in g['righe'] if 'Ingegneria' in x]
                if P is E: atteso(g['alto'] == 0, f"E, senza quei moduli, {ora}: {g['righe']} {g['novita']}"); continue
                atteso(len(s) == (1 if sem else 0) and all(v in ' '.join(s) for v in sem or []) and len(i) == (1 if ing else 0) and all(v in ' '.join(i) for v in ing or []), f"{nome}, {ora or 'il primo giorno'}: {g['righe']}")
        await date(None, ["Ultimo giorno per chiedere l'ISEE", 'domani'], None)
        for P, dove in ((C, "FM.sezioneAperta() === 'semestre'"), (R, "document.querySelector('#fmTit').textContent === 'Semestre'")):
            await P.click('#fmArr .arr-r button'); await P.wait_for_timeout(900); atteso(await P.evaluate(dove) and await P.locator('#sfTesta').count() == 1, 'un tocco apre la pagina del modulo')

        # ---- i giorni che passano ----
        # l'ultimo giorno di un periodo sta in testa alla giornata, poi si va con l'ora: il turno delle 8, la cena delle 20
        await moduli(R, 'c', 'turni'); await il_giorno('[2027,0,8,7,0,0]', C, R); await R.evaluate(CENA, [0, '20:00', {'n': 'Cena'}])
        for P in (C, R): await P.evaluate(TURNI, GIORNI({0: L('08:00', '16:00')}))
        await allinea(C, R)
        for nome, P in (('C', C), ('Marco', R)):
            await oggi(P); await P.click('#fmArr [data-arr=altre]'); g = (await P.evaluate(ARR))['righe']; atteso(len(g) == 4 and any("oggi è l'ultimo giorno" in x for x in g[:2]) and 'Oggi: turno' in g[2] and 'Cena' in g[3], f"{nome}, l'8 gennaio: {g}")
        await date('[2027,0,9,9,0,0]', ['Secondo appello', 'tra 2 giorni', 'lun 11 gen', '8:45'], None)
        await date('[2027,0,11,8,0,0]', ['Secondo appello', 'oggi alle 8:45'], None)
        await date('[2027,0,11,10,0,0]', ['Secondo appello', 'oggi'], None)
        for nome, g in zip(('C', 'Marco'), await il_giorno('[2027,0,21,9,0,0]', C, R)): atteso(len(g['righe']) == 3 and 'rifiutare i voti' in g['righe'][0] and 'oggi' in g['righe'][0] and all(t in x and 'domani alle 16:00' in x for t, x in zip(('Graduatoria nazionale', 'Immatricolazione'), g['righe'][1:])), f"{nome}, il 21 gennaio: la scadenza di oggi non nasconde quelle di domani: {g['righe']}")
        for nome, g in zip(('C', 'Marco'), await il_giorno('[2027,0,22,18,0,0]', C, R)): atteso(len(g['righe']) == 2 and 'Graduatoria nazionale' in g['righe'][0] and g['righe'][0].endswith('oggi ›') and 'Immatricolazione a Medicina' in g['righe'][1] and 'da oggi, fino a gio 28 gen' in g['righe'][1], f"{nome}, la sera del 22 gennaio: {g['righe']}")
        await date('[2027,0,25,9,0,0]', ['Immatricolazione a Medicina', 'fino a gio 28 gen'], None)
        await date('[2027,0,28,9,0,0]', ['Immatricolazione a Medicina', "oggi è l'ultimo giorno"], ['TOLC-I del 17 feb', 'tra 14 giorni'])
        await date('[2027,1,2,9,0,0]', ['Nuove preferenze di sede', 'da oggi, fino a ven 5 feb'], ['TOLC-I del 17 feb', 'tra 9 giorni'])
        await date('[2027,1,9,9,0,0]', ['Seconda assegnazione', 'fino a domani'], ['Iscriversi al TOLC-I del 17 feb', 'tra 2 giorni', 'gio 11 feb', 'entro le 14:00'])
        await date('[2027,1,11,9,0,0]', ['Elenco definitivo di Medicina', 'domani'], ['TOLC-I del 17 feb', 'oggi entro le 14:00'])
        await date('[2027,1,11,15,0,0]', ['Elenco definitivo di Medicina', 'domani'], ['Candidatura', 'tra 6 giorni, mer 17 feb'])
        # il giorno in cui comincia un periodo lungo la riga c'è ancora: era annunciata «domani»
        await date('[2027,1,16,9,0,0]', ['Corsi affini: assegnazione', 'oggi alle 17:00'], ['Candidatura', 'domani'])
        await date('[2027,1,17,9,0,0]', ['Corsi affini: assegnazione', 'fino a sab 20 feb'], ['Candidatura', 'da oggi, fino a mer 21 lug alle 14:00'])
        print('errori', eR + eE + eC); atteso(not (eR + eE + eC), 'nessun errore di pagina'); await b.close()
asyncio.run(main())
