import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'caluso.py'), encoding='utf-8').read())
"""Caluso e Muoviti collegati, i casi difficili (30/12/2026): l'elenco lasciato a metà, una linea lasciata aperta, il doppio tocco, la mappa lenta con la posizione che arriva tardi, la posizione mai chiesta,
la rete che manca prima che l'elenco delle fermate sia mai arrivato. Nell'app di tutti e in quella di Marco."""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); (R, C), err = await telefoni(b)
        # ---- 1. con l'elenco fatto scorrere prima, si riparte dall'alto: le tre fermate con gli arrivi sono le prime ----
        for nome, P in (('app personale', C), ('Marco', R)):
            await muoviti(P); await cerca(P, 'corso'); y = await P.evaluate(SCORSO); await caluso(P); await P.click('#clLista [data-a=mezzi]'); await P.wait_for_timeout(500); x = await v(P); atteso(y >= 200 and x['q'] == 'Porta Susa' and x['su'] == 0, f"{nome}: l'elenco, scorso di {y}, con Porta Susa riparte dall'alto: {x['su']}")
            await cerca(P, 'corso'); y = await P.evaluate(SCORSO); await muoviti(P); await P.evaluate(APRI_FOGLIO); await P.wait_for_timeout(300); x = await v(P); atteso(y >= 200 and x['q'] == '' and x['su'] == 0, f"{nome}: anche dalla barra: {x['su']}")
            await muoviti(P); await cerca(P, '4'); await P.click('.vc-corpo [data-linea]:visible'); await P.wait_for_timeout(300); l = await P.locator('[data-a=linee]:visible').count(); await caluso(P); await P.click('#clLista [data-a=mezzi]'); await P.wait_for_timeout(500); x = await v(P); atteso(l == 1 and len(x['carte']) > 2 and 'PORTA SUSA' in x['carte'][0][1], f"{nome}: una linea lasciata aperta lascia il posto a Porta Susa {l, x['q'], x['carte'][:1]}")
        # ---- 2. il secondo colpo di un doppio tocco non tocca la pagina appena aperta: né Caluso dal risultato, né le fermate da «Mezzi a Porta Susa» ----
        for nome, P in (('app personale', C), ('Marco', R)):
            for w, h in ((320, 700), (834, 1210)):
                await P.set_viewport_size({'width': w, 'height': h}); await caluso(P); await P.click('#clCmd [data-verso=da]'); await P.click('#clCmd [data-dove=torino]'); await P.wait_for_timeout(100); prima = await P.evaluate(TRENI)
                for x_ in (.2, .5, .8): await muoviti(P); await cerca(P, 'caluso'); await due_tocchi(P, '.vc-corpo [data-modulo=caluso]', x_); dopo = await P.evaluate(TRENI); atteso(dopo == prima, f"{nome}, {w} punti: un doppio tocco sul risultato non cambia la pagina Caluso {prima} {dopo}")
            await schermo(P, *TELEFONI['telefono a'])
            for y in (560, 610): # sotto il dito, a 560 il nome della prima fermata, a 610 la riga di una linea
                viste = []
                for tocchi in (1, 2):
                    await caluso(P); m = await P.evaluate(A_META, ['#clLista [data-a=mezzi]', y])
                    if tocchi == 2: await due_tocchi(P, '#clLista [data-a=mezzi]')
                    else: await P.click('#clLista [data-a=mezzi]'); await P.wait_for_timeout(600)
                    viste.append(await P.evaluate(FERME))
                atteso(abs(m - y) < 8 and viste[0] == viste[1] and viste[0][1] == 'Porta Susa' and viste[0][3] > 2, f"{nome}: un doppio tocco su «Mezzi a Porta Susa» (a {m}) non tocca le fermate {viste}")
        # ---- 3. la mappa si carica piano e la posizione, chiesta aprendo Muoviti un attimo prima, arriva quando Porta Susa è già in vista: non se ne va ----
        for nome, P in (('app personale', C), ('Marco', R)):
            await P.context.route(MAPPA, lenta); await P.add_init_script(GPS); await P.reload(); await P.wait_for_timeout(700); await P.evaluate(TOGLI); LENTA['porta'] = asyncio.Event(); await muoviti(P); await finche(P, "() => attesaGps.length > 0", None, 3000)
            chieste = await P.evaluate("attesaGps.length"); await caluso(P); await P.evaluate(SALTI); x = await P.evaluate("() => { document.querySelector('#clLista [data-a=mezzi]').click(); return (" + VEDI + ")(); }"); LENTA['porta'].set(); LENTA['porta'] = None
            atteso(x['q'] == 'Porta Susa' and x['foglio'] == 'mezzo' and x['carte'] and all('PORTA SUSA' in c[1] for c in x['carte']), f"{nome}: nello stesso istante del tocco casella, foglio ed elenco dicono già Porta Susa, così la mappa non può fermarsi altrove {x['q'], x['foglio'], [c[1] for c in x['carte'][:2]]}")
            await finche(P, TRE_VISTE, None, 5000); x = await v(P); atteso(chieste == 1 and all(c[0] in x['viste'] for c in x['carte'][:3]) and len(x['carte']) > 2, f"{nome}: la mappa, appena pronta, è su Porta Susa {chieste, x['q'], x['viste']}"); s = await P.evaluate("salti"); atteso(s <= 1, f"{nome}: ci va senza farsi vedere prima da un'altra parte ({s} fotogrammi altrove)")
            await P.evaluate("() => attesaGps.forEach(ok => ok({ coords: { latitude: 45.0711, longitude: 7.6857 } }))"); await finche(P, "() => document.querySelector('.vc-corpo .vc-t small').textContent.includes('➤')", None, 4000); await P.wait_for_timeout(300); x = await v(P)
            atteso('➤' in await P.evaluate("document.querySelector('.vc-corpo .vc-t small').textContent") and all(c[0] in x['viste'] for c in x['carte'][:3]), f"{nome}: arrivata la posizione si vedono le distanze, ma la mappa resta su Porta Susa {x['viste']}")
            await P.evaluate("() => [...document.querySelectorAll('.vc-campo [data-mz=c]')].find(b => b.offsetHeight).click()"); await P.evaluate("() => attesaGps.splice(0).forEach(ok => ok({ coords: { latitude: 45.0711, longitude: 7.6857 } }))"); await P.wait_for_timeout(500); x = await v(P); atteso(not any(c[0] in x['viste'] for c in x['carte'][:3]), f"{nome}: ◎ invece riporta su di sé, anche con una ricerca aperta {x['viste']}")
        # ---- 4. la posizione non si è ancora mai chiesta (app riaperta, permesso da dare): ✕ la chiede, come entrando dalla barra ----
        for nome, P in (('app personale', C), ('Marco', R)):
            await P.add_init_script("navigator.permissions.query = () => Promise.resolve({ state: 'prompt' });"); await caluso(P); await P.evaluate("() => Object.keys(localStorage).filter(k => /vicino-(zona|no)/.test(k)).forEach(k => localStorage.removeItem(k))"); await riapre(P)
            if P is R: await caluso(P) # l'app personale si riapre su Caluso, senza passare da Oggi
            await P.click('#clLista [data-a=mezzi]'); await finche(P, "() => (" + VEDI + ")().carte.length > 2", None, 5000); prima = await P.evaluate("attesaGps.length"); await P.click(CROCE); await P.wait_for_timeout(300); dopo = await P.evaluate("attesaGps.length")
            await P.evaluate("() => attesaGps.splice(0).forEach(ok => ok({ coords: { latitude: 45.0711, longitude: 7.6857 } }))"); await finche(P, "() => (" + VEDI + ")().carte.length > 0", None, 4000); x = await v(P); atteso([prima, dopo] == [0, 1] and x['carte'] and x['q'] == '', f"{nome}: ✕ chiede la posizione una volta e mostra le fermate vicine {prima, dopo, x['carte'][:1]}")
        # ---- 5. senza rete, con l'elenco delle fermate mai arrivato: lo dice in italiano, e «Riprova» porta dove si voleva andare ----
        for nome, P in (('app personale', C), ('Marco', R)):
            await P.add_init_script(MURO); await caluso(P); await P.evaluate("sessionStorage.senzaElenco = 1"); await riapre(P); await caluso(P); await P.click('#clLista [data-a=mezzi]'); await P.wait_for_timeout(600)
            t = await P.evaluate(GUASTO); atteso(t and 'controlla la rete' in t[0] and 'fetch' not in t[0].lower() and t[1] >= 44, f"{nome}: senza l'elenco delle fermate lo dice e offre «Riprova» {t}")
            await P.evaluate("() => { delete sessionStorage.senzaElenco; const b = [...document.querySelectorAll('[data-a=rifai]')].find(b => b.offsetHeight); if (b) b.click(); }"); await finche(P, "() => (" + VEDI + ")().carte.length > 2", None, 5000); x = await v(P); atteso(len(x['carte']) > 2 and 'PORTA SUSA' in x['carte'][0][1] and x['q'] == 'Porta Susa', f"{nome}: tornata la rete, «Riprova» mostra Porta Susa {x['q'], x['carte'][:1]}")
        print('errori', sum(err, [])); await b.close()
asyncio.run(main())
