import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'caluso.py'), encoding='utf-8').read())
"""Caluso e Muoviti collegati (29/12/2026): dalla pagina Caluso un tasto apre la ricerca di Muoviti sulle fermate di Porta Susa, con gli arrivi e la mappa lì;
in Muoviti, cercando «Caluso», il primo risultato apre la pagina Caluso. Uguale nelle app di tutti e in quella di Marco, e solo per chi ha il modulo."""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); (R, C, D), err = await telefoni(b, 'cd', acceso=False)
        # ---- 1. senza il modulo: cercando «Caluso» solo le fermate di Torino, com'è sempre stato ----
        await muoviti(R); x = await cerca(R, 'caluso'); atteso(x['carte'] and not x['riga'] and x['primo'] != 'caluso', f"Marco, il modulo non è di nessuno: solo le fermate {x['primo'], x['riga'], len(x['carte'])}")
        await moduli(R, 'c', 'caluso'); await allinea(C, D, R)
        await muoviti(D); x = await cerca(D, 'caluso'); atteso(x['carte'] and 'CALUSO' in x['carte'][0][1] and not x['riga'], f"chi non ha il modulo trova solo le fermate {x['riga'], x['carte'][:1]}")
        for nome, P in (('app personale', C), ('Marco', R)):
            await riapre(P, 1500)
            # ---- 2. dalla pagina Caluso ai mezzi di Porta Susa: Muoviti non è ancora stato aperto, e GTT non risponde ----
            x = await caluso(P); atteso(x['caluso'] and x['tasto'] and 'Porta Susa' in x['tasto'][0] and x['tasto'][1] >= 44, f"{nome}: verso Torino c'è il tasto per Porta Susa {x['tasto']}")
            if not x['tasto']: continue
            for sel, c in (('[data-dove=chivasso]', 0), ('[data-dove=ivrea]', 0), ('[data-dove=bus]', 0), ('[data-verso=a]', 0), ('[data-dove=torino]', 1), ('[data-verso=da]', 1)):
                await P.click('#clCmd ' + sel); x = await v(P); atteso(bool(x['tasto']) == bool(c), f"{nome}: il tasto c'è solo se si va o si viene da Torino ({sel}: {x['tasto']})")
            GTT.update(chieste=[], fermo=asyncio.Event()); await P.click('#clLista [data-a=mezzi]'); await finche(P, TRE_VISTE, None, 5000); x = await v(P)
            atteso(x['trasporti'] and 'Cerca' in x['cerca'] and x['q'] == 'Porta Susa' and x['foglio'] == 'mezzo', f"{nome}: si apre la ricerca con «Porta Susa» già scritto e il foglio a metà {[x[k] for k in ('trasporti', 'cerca', 'q', 'foglio')]}")
            primi = x['carte'][:3]; atteso(len(primi) == 3 and all('PORTA SUSA' in c[1] for c in primi) and all(c[0] in x['viste'] for c in primi), f"{nome}: le fermate di Porta Susa, e la mappa è già lì prima che GTT risponda {[c[:2] for c in primi]} {x['viste']}")
            GTT['fermo'].set(); GTT['fermo'] = None; await finche(P, "() => (" + VEDI + ")().carte.slice(0, 3).every(c => c[2].includes('aggiornato alle'))", None, 5000); x = await v(P)
            atteso(all('aggiornato alle' in c[2] and '22 min' in c[3] for c in x['carte'][:3]), f"{nome}: gli arrivi compaiono da soli {[c[2:] for c in x['carte'][:3]]}"); cod = {c[0] for c in x['carte']}; atteso(set(GTT['chieste']) <= cod, f"{nome}: a GTT si chiedono solo quelle fermate {GTT['chieste']}")
            await P.click(CROCE); await P.wait_for_timeout(500); x = await v(P); atteso(x['q'] == '' and x['trasporti'] and x['carte'] and 'PORTA SUSA' not in x['carte'][0][1], f"{nome}: ✕ torna alle fermate vicine {x['q'], x['carte'][:1]}")
            # ---- 3. la seconda volta, con Muoviti lasciato su un'altra pagina: si arriva lo stesso su «Cerca» ----
            await P.evaluate("() => [...document.querySelectorAll('.pgt button')].find(b => b.offsetHeight && b.innerText.includes('Metro')).click()"); await P.wait_for_timeout(700); await caluso(P); await P.click('#clLista [data-a=mezzi]')
            await finche(P, TRE_VISTE, None, 5000); x = await v(P); atteso('Cerca' in x['cerca'] and x['q'] == 'Porta Susa' and x['foglio'] == 'mezzo' and all(c[0] in x['viste'] for c in x['carte'][:3]), f"{nome}: anche se Muoviti era sulla metro {x['cerca'], x['q'], x['foglio'], x['viste']}")
            await muoviti(P); x = await v(P); atteso(x['q'] == '' and x['foglio'] == 'chiuso', f"{nome}: dalla barra Muoviti riparte dalle fermate vicine {x['q'], x['foglio']}")
            # ---- 4. in Muoviti, cercando «Caluso»: il primo risultato porta a treni e bus, sotto restano le fermate ----
            for t, c in (('ca', 0), ('cal', 1), ('calv', 0), ('alus', 0), ('Caluso ', 1), ('valperga caluso', 0), ('porta susa', 0)): x = await cerca(P, t); atteso((x['primo'] == 'caluso') == bool(c) and bool(x['riga']) == bool(c), f"{nome}: «{t}» → {'prima' if c else 'niente'} Caluso ({x['primo']!r}, {x['riga']!r})")
            x = await cerca(P, 'caluso'); atteso(x['alta'] >= 44 and 'Caluso' in x['riga'] and 'reni e bus' in x['riga'] and any('CALUSO' in c[1] for c in x['carte']), f"{nome}: il risultato dice che cosa apre, e le fermate di Torino restano {x['alta'], x['riga'], x['carte'][:1]}")
            await P.click('.vc-corpo [data-modulo=caluso]'); await P.wait_for_timeout(700); x = await v(P); atteso(x['caluso'] and not x['trasporti'], f"{nome}: toccandolo si apre la pagina Caluso {x['caluso'], x['trasporti']}")
        # ---- 5. un'app rimasta alla versione di prima, senza il passaggio: niente tasto; Regia toglie il modulo: niente risultato ----
        await caluso(C); await C.evaluate("() => { delete window.FM_VAI; }"); await C.click('#clCmd [data-dove=ivrea]'); await C.click('#clCmd [data-dove=torino]'); x = await v(C); atteso(x['caluso'] and not x['tasto'], f"senza il passaggio nell'app il tasto non c'è {x['tasto']}")
        await C.reload(); await C.wait_for_timeout(1500); await muoviti(C); x = await cerca(C, 'caluso'); atteso(x['riga'], 'prima di toglierlo il risultato c\'è')
        await R.evaluate("() => { const m = FM.mio(); m.moduli.c.caluso = false; m.moduliT.c = Object.assign({}, m.moduliT.c, { caluso: Date.now() }); return FM.sync(); }"); await R.wait_for_timeout(700); await allinea(C, R)
        for nome, P in (('app personale', C), ('Marco', R)): await muoviti(P); x = await cerca(P, 'caluso'); atteso(x['carte'] and not x['riga'], f"{nome}: tolto il modulo, cercando «Caluso» restano solo le fermate {x['riga']}")
        print('errori', sum(err, [])); await b.close()
asyncio.run(main())
