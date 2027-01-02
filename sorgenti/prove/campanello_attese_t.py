"""Campanello · quello che si vede mentre si aspetta l'iPhone o Apple (2/1/2027).
- mentre Apple non risponde la finestra si può chiudere, e quello che si è chiesto va avanti da solo; i tasti delle Impostazioni e della chat dicono che si sta aspettando, e poi tornano com'erano;
- i tasti della finestra si vedono sempre tutti, interi, anche col telefono di traverso, su uno schermo piccolo e con le scritte grandi: scorre solo il testo."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
TIPO = "t => (document.querySelector('.fm-camp') || { dataset: {} }).dataset.t === t"
SVELTO = "() => { const st = window.setTimeout; window.setTimeout = (f, ms, ...a) => st(f, ms >= 5000 ? ms / 20 : ms, ...a); }"
async def di_traverso(P, w, h, giu=21, lati=62):
    await schermo(P, w, h, 0, giu); await _CDP[id(P)].send('Emulation.setSafeAreaInsetsOverride', {'insets': {'top': 0, 'topMax': 0, 'bottom': giu, 'bottomMax': giu, 'left': lati, 'leftMax': lati, 'right': lati, 'rightMax': lati}}); await P.wait_for_timeout(150)
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); C, eC = await persona(b, R, 'c'); D, eD = await persona(b, R, 'd'); await allinea(R, C, D, R)
        for P in (R, C, D): await pronto(P); await schermo(P, 402, 874, 62, 34); await altrove(P)
        await collega(b, R); await allinea(C, D)

        # 1. Apple non risponde: la finestra si può chiudere, e quello che si è chiesto va avanti da solo. I tasti delle Impostazioni dicono che si sta aspettando
        # chiusa mentre aspetta, e Apple alla fine non risponde: com'è andata si legge nelle Impostazioni
        await D.evaluate("() => { localStorage._appeso = 'iscrizione'; }"); await domani(D, 'd'); await riaperta(D); await D.evaluate(TOGLI); await D.evaluate("() => { const st = window.setTimeout; window.setTimeout = (f, ms, ...a) => st(f, ms >= 5000 ? ms / 8 : ms, ...a); }"); atteso(await compare(D), 'la finestra'); await D.click('.fm-camp [data-camp=si]'); await D.wait_for_timeout(650)
        await D.click('.fm-camp button:not([disabled])'); atteso(await chiusa(D), 'chiusa mentre aspetta'); await D.evaluate("() => { apri('imp'); }"); prima = await D.evaluate("() => document.body.innerText.includes('Apple non risponde')"); atteso(not prima and await finche(D, "() => document.body.innerText.includes('Apple non risponde')", None, 5000) and await chiusa(D), 'Apple non risponde, a finestra chiusa: si legge nelle Impostazioni'); await altrove(D); await D.evaluate("() => { delete localStorage._permesso; }")
        # e se invece risponde, si attiva
        await D.evaluate("() => { localStorage._appeso = 'iscrizione'; }"); await domani(D, 'd'); await riaperta(D); await D.evaluate(TOGLI); atteso(await compare(D), 'la finestra'); await D.click('.fm-camp [data-camp=si]'); await D.wait_for_timeout(650) # per mezzo secondo non ascolta: il tasto è cambiato sotto il dito
        tasti = (await foglio(D))['tasti']; atteso([t[0] for t in tasti] == ['Attendo…', 'Chiudi'], f'mentre aspetta: {tasti}'); await D.click('.fm-camp button:not([disabled])'); atteso(await chiusa(D), 'si chiude anche mentre aspetta')
        atteso(await D.evaluate("() => localStorage['fm-d-noCampana'] || ''") in ('', '0'), 'e non è un no'); await D.evaluate("() => { delete localStorage._appeso; _sblocca(); }"); atteso(await finche(D, "() => FM.campanello.acceso()") and await D.evaluate("() => !document.querySelector('.fm-camp')"), 'quando Apple risponde si attiva, senza altre finestre')
        await D.evaluate("() => { apri('imp'); }"); await D.wait_for_timeout(250); await D.evaluate("() => { localStorage._appeso = 'via'; }"); await D.evaluate(SVELTO); scritta = "s => { const b = document.querySelector(s); return b && [b.innerText.trim(), b.disabled]; }"
        await D.click('[data-a=campanavia]'); await D.wait_for_timeout(100); v = await D.evaluate(scritta, '[data-a=campanavia]'); atteso(v == ['Attendo…', True], f'spegnendo dice che aspetta: {v}'); await D.evaluate("() => { delete localStorage._appeso; _sblocca(); }"); atteso(await finche(D, "() => !!document.querySelector('#vista [data-a=pallino], [data-a=pallino]')"), 'spento'); await D.wait_for_timeout(500) # subito dopo il tasto non ascolta: sotto il dito è cambiato
        await D.evaluate("() => { localStorage._appeso = 'iscrizione'; }"); nome = (await D.evaluate(scritta, '[data-a=pallino]'))[0]; await D.click('[data-a=pallino]'); await D.wait_for_timeout(100); v = await D.evaluate(scritta, '[data-a=pallino]'); atteso(v == ['Attendo…', True], f'attivando dice che aspetta: {v}')
        atteso(await finche(D, "() => document.body.innerText.includes('Apple non risponde')", None, 5000) and await D.evaluate(scritta, '[data-a=pallino]') == [nome, False], f'non risponde: il tasto torna com\'era: {await D.evaluate(scritta, "[data-a=pallino]")}')
        # nella chat la barra non si riscrive se non cambia niente: il tasto torna com'era lo stesso, anche la seconda volta
        await D.evaluate("() => { localStorage['fm-d-noCampana'] = '0'; }"); await chat(D); await D.wait_for_timeout(500); atteso((await D.evaluate(scritta, '.ch-inv [data-a=pallino]')) == ['Attiva', False], 'la barra nella chat')
        for volta in (1, 2): await D.click('.ch-inv [data-a=pallino]'); await D.wait_for_timeout(100); v = await D.evaluate(scritta, '.ch-inv [data-a=pallino]'); await D.wait_for_timeout(1400); w = await D.evaluate(scritta, '.ch-inv [data-a=pallino]'); atteso(v == ['Attendo…', True] and w == ['Attiva', False], f'nella chat, volta {volta}: {v} {w}')
        await D.evaluate("() => { delete localStorage._appeso; window._sblocca && _sblocca(); }")

        # 2. i tasti della finestra si vedono tutti, interi, senza scorrere: di traverso e su uno schermo piccolo, con le scritte come le vuole ognuno. Il testo sopra, se non ci sta, scorre
        VISTI = """() => { const d = document.querySelector('.fm-camp [role=dialog]'), R = d.getBoundingClientRect(), l = [...d.querySelectorAll('button')].map(x => { const r = x.getBoundingClientRect(), su = [r.top + 3, r.bottom - 3].every(y => document.elementFromPoint(r.left + r.width / 2, y) === x); return su && r.top >= R.top && r.bottom <= R.bottom && r.height >= 44; });
          d.scrollTop = 1e6; const p = [...d.querySelectorAll('p')].pop().getBoundingClientRect(), b = d.querySelector('button').getBoundingClientRect(), fine = p.bottom <= b.top + 1; d.scrollTop = 0; return { tasti: l, fine, dentro: R.top >= 0 && R.bottom <= innerHeight && R.left >= 0 && R.right <= innerWidth }; }"""
        async def guarda(P, tipo):
            for z in (1, 1.12, 1.25):
                await P.evaluate("z => { document.body.style.zoom = z === 1 ? '' : z; }", z)
                for m in ((844, 390, 21, 47), (874, 402, 21, 62), (667, 375, 0, 0), (320, 568, 0, 0)): await di_traverso(P, *m); v = await P.evaluate(VISTI); atteso(len(v['tasti']) == 2 and all(v['tasti']) and v['fine'] and v['dentro'], f'«{tipo}» {m[0]}×{m[1]}, scritte {z}: {v}')
            await P.evaluate("() => { document.body.style.zoom = ''; }"); await schermo(P, 402, 874, 62, 34)
        await domani(C, 'c'); await altrove(C); await assente(C); atteso(await compare(C), 'la richiesta'); await guarda(C, 'chiedi'); await C.click('.fm-camp [data-camp=no]'); await chiusa(C)
        await D.evaluate("() => { localStorage._permesso = 'granted'; localStorage['fm-d-campana'] = '\"\"'; localStorage['fm-d-noCampana'] = '0'; localStorage['fm-d-campanaDaDire'] = '0'; delete localStorage._push; }"); await altrove(D); await assente(D); atteso(await compare(D) and await D.evaluate(TIPO, 'attivo'), f'chi aveva già il permesso: {await foglio(D)}'); await guarda(D, 'attivo')

        # 3. l'iPhone non lascia togliere un avviso comparso da meno di trenta secondi: letto il messaggio, l'app ci riprova da sola, una volta (qui i secondi lunghi passano venti volte più in fretta: 1,5 invece di 30)
        await D.click('.fm-camp [data-camp=ok]'); await chiusa(D); await allinea(D, R); await manda(R, 'Per Dario'); await allinea(R, D); atteso(await D.evaluate('() => FM.nonLetti()') == 1, 'un messaggio da leggere')
        await D.evaluate("() => { const nato = Date.now(); window._tolte = []; window._centro = [{ close: () => { const ha = Date.now() - nato; _tolte.push(ha); if (ha > 1500) _centro = []; } }]; ServiceWorkerRegistration.prototype.getNotifications = async () => _centro.slice(); }")
        await chat(D); await finche(D, '() => FM.nonLetti() === 0 && _tolte.length > 0'); tolte = await D.evaluate('() => _tolte.slice()'); atteso(len(tolte) == 1 and tolte[0] < 1200 and await D.evaluate('() => _centro.length') == 1, f'letto subito: l\'avviso non si lascia togliere {tolte}')
        atteso(await finche(D, '() => _centro.length === 0', None, 2500), f'dopo un po\' l\'app lo toglie da sola: {await D.evaluate("() => _tolte")}'); await D.wait_for_timeout(1800); tolte = await D.evaluate('() => _tolte'); atteso(len(tolte) == 2, f'e una volta basta: {tolte}')
        print('errori', eR, eC, eD); await b.close()
asyncio.run(main())
