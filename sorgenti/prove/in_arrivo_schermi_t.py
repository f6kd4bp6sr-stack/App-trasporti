import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'arrivo.py'), encoding='utf-8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'leggibile.py'), encoding='utf-8').read())
"""«In arrivo» in cima a Oggi (29/12/2026): al massimo tre righe dalla più vicina, il resto dietro «Altre», e com'è su tutti gli schermi, chiaro e scuro, nelle app di tutti e in quella di Marco."""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); C, eC = await persona(b, R, 'c')
        for P in (R, C): await schermo(P, *TELEFONI['telefono a'])
        FILE['v'] = {'semestre': [NUOVA], 'caluso': [{**NUOVA, 't': 'Sciopero'}], 'ingegneria': [NUOVA, {**NUOVA, 't': 'Bando'}]}
        await moduli(R, 'c', 'messaggi', 'semestre', 'ingegneria', 'caluso', 'turni')
        # ---- al massimo tre righe, dalla più vicina; quello che avanza è a un tocco, e tornando in Oggi si riparte da tre ----
        await R.evaluate(CENA, [0, '20:00', {'n': 'Cena stasera'}]); await R.evaluate(CENA, [4, '20:00', {'n': 'Cena tra quattro giorni'}]); await R.evaluate("() => { FM.sondaggio('Tombola?', ['Sì', 'No']); return FM.sync(); }"); await allinea(C); await C.evaluate(TURNI, GIORNI({0: L('08:00', '16:00')}))
        g = await oggi(C); atteso(len(g['righe']) == 3 and 'Oggi: turno' in g['righe'][0] and 'Cena stasera' in g['righe'][1] and 'ISEE' in g['righe'][2] and g['altre'].startswith('Altre 2 cose'), f"tre righe, dalla più vicina: {g['righe']} {g['altre']}")
        # chi ascolta lo schermo sente di quale invito sono i tre tasti; e se un modulo si rompe il resto rimane
        atteso(await C.evaluate("() => { const s = document.querySelector('#fmArr .ev-s'); return [s.getAttribute('role'), s.getAttribute('aria-label')]; }") == ['group', 'Cena stasera'], "i tre tasti portano il nome dell'invito")
        await C.evaluate("() => { const m = FM.moduli.semestre; m._d = m.date; m.date = () => { throw new Error('rotto apposta'); }; }"); g2 = await oggi(C); atteso(len(g2['righe']) == 3 and 'Cena stasera' in g2['righe'][1] and len(g2['novita']) == 3, f"un modulo che si rompe non porta via gli inviti: {g2['righe']} {g2['novita']}"); await C.evaluate("() => { const m = FM.moduli.semestre; m.date = m._d; }"); await oggi(C)
        atteso(all(h >= 44 and w >= 44 for t, h, w in g['tasti']), f"ogni tasto è comodo da toccare: {g['tasti']}")
        await due_tocchi(C, '#fmArr [data-arr=altre]'); g = await C.evaluate(ARR); atteso(await C.evaluate('pagina') == 'casa', '«Altre» toccato due volte non apre la riga che arriva sotto il dito')
        atteso(len(g['righe']) == 5 and 'Tombola' in g['righe'][3] and 'quattro giorni' in g['righe'][4] and not g['altre'], f"«Altre 2» le apre lì: {g['righe']}")
        await C.evaluate("() => window.dispatchEvent(new CustomEvent('fm-sync'))"); await C.wait_for_timeout(200); g = await C.evaluate(ARR); atteso(len(g['righe']) == 5, f"una sincronizzazione non le richiude: {len(g['righe'])}")
        for dove in (120, 9999): await C.evaluate("y => scrollTo(0, y)", dove); await C.wait_for_timeout(150); y = await C.evaluate("Math.round(scrollY)"); await C.evaluate("() => window.dispatchEvent(new CustomEvent('fm-sync'))"); await C.wait_for_timeout(300); atteso(y >= 100 and await C.evaluate("Math.round(scrollY)") == y, f"e non riporta la pagina in cima: era a {y}, adesso a {await C.evaluate('Math.round(scrollY)')}")
        await C.evaluate("() => scrollTo(0, 0)")
        g = await oggi(C); atteso(len(g['righe']) == 3, f"tornando in Oggi si riparte da tre: {len(g['righe'])}")

        # ---- su tutti gli schermi, chiaro e scuro ----
        await R.evaluate(TURNI, GIORNI({0: L('08:00', '16:00')})); await C.evaluate(CENA, [3, '20:00', {'n': 'Una cena dal nome molto lungo, con gli zii e tutti i cugini che arrivano da lontano', 'd': 'Ristorante dal nome altrettanto lungo, in fondo al viale'}]); await allinea(C, R)
        for nome, P in (('C', C), ('Marco', R)):
            for dove, m in (('16 Pro', TELEFONI['telefono a']), ('iPhone 14', TELEFONI['telefono b']), ('stretto', (320, 568, 0, 0)), ('iPad', (834, 1210, 24, 20)), ('iPad di traverso', (1210, 834, 24, 20))):
                await schermo(P, *m); g = await oggi(P); pr = await P.evaluate(CHK if P is C else CHK.replace("'main *,#fmDis,nav *,header *'", "'#fmArr *'")); atteso(not pr and len(g['righe']) == 3 and len(g['novita']) == 3 and all(h >= 44 and w >= 44 for t, h, w in g['tasti']), f"{nome}, {dove}: {pr} {len(g['righe'])} righe, {g['novita']}, {[x for x in g['tasti'] if x[1] < 44 or x[2] < 44]}")
                print(f"{nome:6}{dove:18} alto {g['alto']}: {g['righe']} {g['altre']} {g['novita']}")
            await schermo(P, 320, 568, 0, 0); await oggi(P); await P.click('#fmArr [data-arr=altre]'); r = await P.evaluate("() => [...document.querySelectorAll('#fmArr .arr-t > *')].map(x => [x.textContent.slice(0, 24), Math.round(x.offsetHeight / parseFloat(getComputedStyle(x).lineHeight)), x.scrollHeight > x.offsetHeight + 4])")
            atteso(all(x[1] <= 2 for x in r) and (P is C or any(x[2] and x[0].startswith('Una cena dal nome') for x in r)), f"{nome}, stretto, aperte tutte: un titolo lunghissimo si ferma a due righe: {r}")
            await schermo(P, *TELEFONI['telefono a'])
            for tema in ('light', 'dark'): await P.emulate_media(color_scheme=tema); await oggi(P, 700); mis, male = await leggibile(P, radici=('#fmArr',)); atteso(mis >= 9 and not male, f'{nome} {tema}: ogni scritta si legge (misurate {mis}): {male[:5]}')
        print('errori', eR + eC); atteso(not (eR + eC), 'nessun errore di pagina'); await b.close()
asyncio.run(main())
