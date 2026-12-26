import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
"""Messaggi: leggere senza sorprese. Si apre dal primo messaggio nuovo (o dal fondo) e «letto» vuol dire passato sullo schermo; chi legge in alto resta dov'è e
vede quanti ne sono arrivati; il messaggio fissato resta in vista; l'elenco non scivola via da sotto agli occhi."""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c')
        await scrive(R, [[f'v{i}', 3000 - i * 20, f'Messaggio di prima numero {i}: una riga qualsiasi per riempire la pagina'] for i in range(40)]); await scrive(B, [['m1', 5, 'Testo originale'], ['m2', 3, 'Ultimo mio']]); await allinea(R, B, C); await B.evaluate("() => { FM.fissa('v5'); return FM.sync(); }"); await allinea(R, B)

        # 1. aprendo la chat: ultimo messaggio, messaggio fissato e riga di spiegazione tutti in vista, in Family e nell'app di Marco
        for n, P in (('Family', B), ('Muoviti', R)):
            await chat(P); v = await P.evaluate(DOVE, 'Ultimo mio'); atteso(bene(v) and v[1] < 90, f'{n}: aprendo si vede l\'ultimo messaggio, subito sopra la casella: {v}')
            atteso(await P.evaluate(FISSO) is True, f'{n}: il messaggio fissato si vede appena aperta la chat'); await P.evaluate(SCORRI, 900); await P.wait_for_timeout(200); atteso(await P.evaluate(FISSO) is True, f'{n}: e resta in vista scorrendo')
            await P.evaluate(SCORRI, -1); await P.wait_for_timeout(150); h = await P.evaluate("() => { const h = document.querySelector('.mhint'), n = document.querySelector('nav:not([hidden]), #fmTab').getBoundingClientRect(); if (!h || !h.offsetHeight) return null; const r = h.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!e && (e === h || h.contains(e)); }")
            atteso(h is True, f'{n}: la riga «Tocca un messaggio…» si legge: {h}'); atteso(await P.evaluate(GIU) == '', f'{n}: in fondo il tasto ↓ non serve')

        # 2. chi legge in alto resta dov'è e vede quanti ne sono arrivati; non risultano letti finché non li vede
        await B.evaluate("() => document.activeElement.blur()"); await B.evaluate(SCORRI, 700); await B.wait_for_timeout(200); y0 = await B.evaluate(QUANTO); await manda(R, 'Novità uno', 'Novità due'); await allinea(B); await B.wait_for_timeout(250)
        v = [await B.evaluate(QUANTO), await B.evaluate(GIU), await B.evaluate("FM.nonLetti()"), await B.evaluate("() => (document.querySelector('nav [data-k=messaggi] em') || {}).innerText || ''")]; atteso(abs(v[0] - y0) <= 2 and '2 nuovi' in v[1] and v[2] == 2 and v[3] == '2', f'resta dov\'è, «↓ 2 nuovi», ancora da leggere: {y0} {v}')
        await allinea(R); atteso(await R.evaluate("() => { const m = FM.messaggi().find(x => x.x === 'Novità due'); return (((FM.tutti().b || {}).lett || {}).tutti || 0) < m.t; }"), 'e chi li ha scritti non vede la spunta di lettura')
        await B.evaluate("() => document.querySelector('[data-a=giu]') && document.querySelector('[data-a=giu]').click()"); await finche(B, "() => FM.nonLetti() === 0"); await B.wait_for_timeout(200); v = [await B.evaluate(DOVE, 'Novità due'), await B.evaluate(GIU), await B.evaluate("FM.nonLetti()"), await B.evaluate("() => (document.querySelector('nav [data-k=messaggi] em') || {}).innerText || ''")]
        atteso(bene(v[0]) and v[1] == '' and v[2] == 0 and v[3] == '', f'toccando il tasto si va in fondo e risultano letti: {v}')

        # 3. tanti messaggi nuovi: si apre dal primo, sotto la riga «Nuovi messaggi»; sono letti quelli passati sullo schermo
        await altrove(B); await manda(R, *[f'Nuovo numero {i:02d}: una riga per riempire' for i in range(25)]); await allinea(B); atteso(await B.evaluate("FM.nonLetti()") == 25, 'venticinque da leggere'); await chat(B)
        v = await B.evaluate(DOVE, 'Nuovo numero 00'); n = await B.evaluate("FM.nonLetti()"); atteso(bene(v) and v[0] < 120, f'si apre dal primo messaggio nuovo: {v}'); atteso(await B.evaluate("() => { const n = document.querySelector('.nuovi'); return !!n && /nuovi/i.test(n.innerText) && n.nextElementSibling.innerText.includes('Nuovo numero 00'); }"), 'preceduto dalla riga «Nuovi messaggi»')
        visti = await B.evaluate("() => { const c = document.querySelector('.compose2').getBoundingClientRect().top; return [...document.querySelectorAll('.thread .msg')].filter(m => /Nuovo numero/.test(m.innerText) && m.getBoundingClientRect().top < c - 10).length; }")
        atteso(0 < n < 25 and abs((25 - n) - visti) <= 1 and str(n) + ' nuov' in await B.evaluate(GIU), f'letti solo quelli sullo schermo: {visti} visti, {n} da leggere, tasto {await B.evaluate(GIU)!r}')
        await B.evaluate(SCORRI, -1); await finche(B, "() => FM.nonLetti() === 0"); atteso(await B.evaluate("FM.nonLetti()") == 0 and await B.evaluate(GIU) == '', f'scorsi fino in fondo: tutto letto: {await B.evaluate("FM.nonLetti()")}')
        # pochi messaggi nuovi: ci stanno, si apre in fondo e la riga si vede
        await altrove(B); await manda(R, 'Solo questo'); await allinea(B); await chat(B); v = [await B.evaluate(DOVE, 'Solo questo'), await B.evaluate(DOVE, '.nuovi'), await B.evaluate("FM.nonLetti()")]; atteso(bene(v[0]) and bene(v[1]) and v[2] == 0, f'un messaggio nuovo: si apre in fondo, con la riga sopra: {v}')

        # 4. l'app torna in primo piano con la chat aperta: vale come riaprirla
        await B.evaluate("() => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => true }); document.dispatchEvent(new Event('visibilitychange')); }"); await manda(R, *[f'Mentre eri via {i:02d}: una riga per riempire' for i in range(25)]); await allinea(B); atteso(await B.evaluate("FM.nonLetti()") == 25, 'app in secondo piano: niente risulta letto')
        await B.evaluate("() => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => false }); document.dispatchEvent(new Event('visibilitychange')); return FM.sync(); }"); await B.wait_for_timeout(900); v = await B.evaluate(DOVE, 'Mentre eri via 00'); n = await B.evaluate("FM.nonLetti()"); atteso(bene(v) and 0 < n < 25, f'tornando si riparte dal primo nuovo: {v}, da leggere {n}')

        # 5. toccando il fissato si arriva al suo messaggio, in vista
        await B.evaluate("() => document.querySelector('.fisso').click()"); await B.wait_for_timeout(1300); v = await B.evaluate(DOVE, 'di prima numero 5:'); atteso(bene(v), f'dal fissato al messaggio: {v}')

        # arriva per ultimo un messaggio partito prima del primo che si vede (scritto senza rete): sotto i 150 non si nasconde mai niente
        await scrive(C, [['tardi', 8990, 'Partito prima di tutti']]); await allinea(B); await B.wait_for_timeout(200); v = await B.evaluate("() => [FM.messaggi().length, document.querySelectorAll('.thread .msg').length, document.querySelector('.thread .msg').innerText, !!document.querySelector('[data-a=precedenti]')]"); atteso(v[0] == v[1] < 150 and 'Partito prima di tutti' in v[2] and not v[3], f'si vedono tutti, anche quello arrivato in ritardo: {v}')

        # 6. molti messaggi: l'elenco non scivola via da sotto agli occhi quando ne arriva uno, e «precedenti» lascia la pagina dov'è
        await scrive(C, [[f'z{i}', 9000 - i, f'Vecchissimo {i}'] for i in range(140)]); await allinea(B); await chat(B); await B.evaluate(SCORRI, 0); await B.wait_for_timeout(200); primo = "() => document.querySelector('.thread .msg').innerText"; p0 = await B.evaluate(primo); n0 = await B.evaluate("() => document.querySelectorAll('.thread .msg').length")
        await manda(R, 'Uno in più'); await allinea(B); await B.wait_for_timeout(200); atteso(n0 == 150 and await B.evaluate(primo) == p0, f'il primo messaggio mostrato resta lo stesso: {n0} {p0!r} {await B.evaluate(primo)!r}')
        t0 = await B.evaluate("() => document.querySelector('.thread .msg').getBoundingClientRect().top"); mid = await B.evaluate("() => document.querySelector('.thread .msg').dataset.mid"); await B.click('[data-a=precedenti]'); await B.wait_for_timeout(300)
        t1 = await B.evaluate("m => [...document.querySelectorAll('.thread .msg')].find(x => x.dataset.mid === m).getBoundingClientRect().top", mid); atteso(abs(t1 - t0) <= 60 and await B.evaluate("() => document.querySelectorAll('.thread .msg').length") == await B.evaluate("FM.messaggi().length"), f'«precedenti»: si aprono tutti e quello che leggevi resta lì: {t0} → {t1}')

        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
