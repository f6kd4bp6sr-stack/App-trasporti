import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
"""Messaggi: scrivere senza sorprese. I tasti di un messaggio si vedono sempre sopra la casella; una correzione a metà e la tastiera restano dove sono quando
arriva un messaggio o la rete va e viene; la casella cresce col testo e non taglia niente di nascosto; dopo l'invio si vede il proprio messaggio."""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c')
        await scrive(R, [[f'v{i}', 3000 - i * 20, f'Messaggio di prima numero {i}: una riga qualsiasi per riempire la pagina'] for i in range(40)]); await scrive(B, [['m1', 5, 'Testo originale'], ['m2', 3, 'Ultimo mio']]); await allinea(R, B, C); await B.evaluate("() => { FM.fissa('v5'); return FM.sync(); }"); await allinea(R, B)

        # 1. toccando l'ultimo messaggio i tasti si vedono tutti, col loro nome
        await chat(B); await B.evaluate(TOCCA, 'Ultimo mio'); await B.wait_for_timeout(450); v = await B.evaluate(DOVE, '.azz'); atteso(bene(v), f'i tasti dell\'ultimo messaggio stanno sopra la casella: {v}')
        t = await B.evaluate("() => [...document.querySelectorAll('.azz button')].map(b => [b.innerText.trim(), b.offsetWidth, b.offsetHeight])"); nomi = ' '.join(x[0] for x in t)
        atteso(all(k in nomi for k in ('Rispondi', 'In alto', 'Modifica', 'Elimina', '❤️')), f'i tasti dicono che cosa fanno: {nomi}'); atteso(all(x[1] >= 44 and x[2] >= 44 for x in t), f'e si toccano bene (almeno 44 punti): {t}')
        x = await B.evaluate("() => document.querySelector('.azz').innerText"); atteso('Non ancora' in x and 'Carlo' in x, f'sui propri messaggi si vede chi non l\'ha ancora letto: {x!r}')
        await B.click('.azz [data-rz="❤️"]'); await B.evaluate(TOCCA, 'Ultimo mio'); await B.wait_for_timeout(250); x = await B.evaluate("() => document.querySelector('.azz').innerText"); atteso(re.search(r'❤️\s*(Bice|tu)', x), f'e chi ha messo le reazioni: {x!r}')
        await B.evaluate(TOCCA, 'Ultimo mio'); await chat(B); atteso(await B.evaluate("() => !document.querySelector('.mhint')"), 'usati i tasti una volta, la riga di spiegazione non occupa più posto')

        # 2. una correzione a metà non si perde quando arriva un messaggio, nemmeno con la tastiera chiusa
        await B.evaluate(TOCCA, 'Testo originale'); await B.click('.azz [data-a=modifica]'); await B.fill('#fmTxt', 'Testo corretto, quasi finito'); await B.evaluate("() => { window._ta = document.querySelector('#fmTxt'); document.activeElement.blur(); }")
        await manda(R, 'Arriva mentre correggi'); await allinea(B); await B.wait_for_timeout(200); v = await B.evaluate("() => [document.querySelector('#fmTxt').value, document.querySelector('.cbar') ? document.querySelector('.cbar').innerText : '', document.querySelector('.thread').innerText.includes('Arriva mentre correggi')]")
        atteso(v[0] == 'Testo corretto, quasi finito' and 'Modifica' in v[1] and v[2], f'la correzione resta com\'era e il messaggio arriva: {v}')
        await B.click('[data-a=invia]'); await B.wait_for_timeout(200); atteso(await B.evaluate("() => FM.messaggi().find(m => m.id === 'm1').x") == 'Testo corretto, quasi finito' and await B.input_value('#fmTxt') == '', 'e si salva sul suo messaggio')
        # lo stesso rispondendo a un messaggio
        await B.evaluate(TOCCA, 'Arriva mentre correggi'); await B.click('.azz [data-a=rispondi]'); await B.fill('#fmTxt', 'Ti rispondo'); await B.evaluate("() => document.activeElement.blur()"); await manda(R, 'E un altro ancora'); await allinea(B); await B.click('[data-a=invia]'); await B.wait_for_timeout(200)
        atteso(await B.evaluate("() => { const l = FM.messaggi(), m = l.find(x => x.x === 'Ti rispondo'); return !!m && (l.find(x => x.id === m.r) || {}).x === 'Arriva mentre correggi'; }"), 'la risposta va al messaggio scelto anche se intanto ne arriva un altro')

        # 3. la casella cresce col testo, fino a circa cinque righe, e torna piccola dopo l'invio
        alta = "() => { const t = document.querySelector('#fmTxt'); return [t.offsetHeight, t.scrollHeight, t.clientHeight]; }"; una = await B.evaluate(alta)
        await B.fill('#fmTxt', 'Allora io passo a prendere il pane, poi mi fermo in farmacia e verso le sei e mezza sono da voi'); v = await B.evaluate(alta); atteso(v[1] <= v[2] + 1 and v[0] > una[0] + 15, f'un testo di tre righe si vede tutto: {una} → {v}')
        await B.fill('#fmTxt', '\n'.join(f'riga {i}' for i in range(30))); await B.wait_for_timeout(100); v = await B.evaluate(alta); w = await B.evaluate(DOVE, 'Ti rispondo'); atteso(90 <= v[0] <= 160 and v[1] > v[2], f'uno molto lungo si ferma e scorre dentro la casella: {v}'); atteso(bene(w), f'e l\'ultimo messaggio resta in vista: {w}')
        await B.fill('#fmTxt', 'x'); atteso((await B.evaluate(alta))[0] == una[0], 'cancellando torna di una riga')

        # 4. troppo lungo: lo dice, non taglia e non invia; accorciato parte intero; intanto la bozza è salva
        await B.fill('#fmTxt', 'a' * 2500); v = await B.evaluate("() => [(document.querySelector('.conta') || {}).innerText || '', document.querySelector('[data-a=invia]').disabled]"); atteso('500' in v[0] and 'troppo' in v[0] and v[1] is True, f'oltre 2000 caratteri dice quanti sono di troppo e non invia: {v}')
        n0 = await B.evaluate("FM.messaggi().length"); await B.evaluate("() => document.querySelector('[data-a=invia]').click()"); await B.wait_for_timeout(100); atteso(await B.evaluate("() => document.querySelector('#fmTxt').value.length") == 2500 and await B.evaluate("FM.messaggi().length") == n0, 'il testo resta tutto nella casella')
        await chat(B); atteso(len(await B.input_value('#fmTxt')) == 2500, 'e resta anche cambiando pagina'); await B.fill('#fmTxt', 'b' * 1990); v = await B.evaluate("() => (document.querySelector('.conta') || {}).innerText || ''"); atteso('10' in v, f'vicino al limite dice quanti ne restano: {v!r}')
        await B.click('[data-a=invia]'); await B.wait_for_timeout(150); atteso(await B.evaluate("() => FM.mio().msgs.slice(-1)[0].x.length") == 1990 and await B.evaluate("() => !(document.querySelector('.conta') || {}).innerText"), 'accorciato, parte intero')
        await B.evaluate("() => { FM.eliminaMsg(FM.mio().msgs.slice(-1)[0].id); return FM.sync(); }")

        # 5. si scrive e la rete cade, poi torna: stessa casella, stessa tastiera; una riga lo dice sopra la casella
        await chat(B); await B.click('#fmTxt'); await B.keyboard.type('sto scri'); await B.evaluate("() => { window._ta = document.activeElement; }"); await stacca(B); await B.evaluate("() => FM.sync()"); await B.wait_for_timeout(250)
        v = await B.evaluate("() => [document.activeElement === window._ta && window._ta.isConnected, window._ta.value, (document.querySelector('.compose2') || {}).innerText.includes('Manca la rete')]"); atteso(v == [True, 'sto scri', True], f'cade la rete: la tastiera resta e la riga lo dice: {v}')
        await B.keyboard.type('vendo'); await riattacca(B); await B.evaluate("() => FM.sync()"); await B.wait_for_timeout(250); v = await B.evaluate("() => [document.activeElement === window._ta && window._ta.isConnected, window._ta.value, document.querySelector('.compose2').innerText.includes('Manca la rete')]"); atteso(v == [True, 'sto scrivendo', False], f'torna la rete: tutto com\'era e la riga sparisce: {v}')
        await B.fill('#fmTxt', '')

        # 6. scrivendo mentre si è in alto si torna in fondo, sul proprio messaggio
        await B.evaluate(SCORRI, 300); await B.wait_for_timeout(200); await B.fill('#fmTxt', 'Scritto stando in alto'); await B.click('[data-a=invia]'); await B.wait_for_timeout(700); v = await B.evaluate(DOVE, 'Scritto stando in alto'); atteso(bene(v), f'il proprio messaggio si vede appena inviato: {v}'); atteso(await B.evaluate("() => !document.querySelector('.nuovi')"), 'e la riga «Nuovi messaggi» non serve più')

        # 7. scorrendo col dito la fila dei messaggi rapidi si vedono gli altri, senza che si apra il menu; altrove il gesto vale ancora
        for n, P, sel in (('Family', B, '#main .chat-t'), ('Muoviti', R, '#fmCorpo .chat-t')):
            await chat(P); await P.evaluate(SCORRI, 0); await P.wait_for_timeout(200); aperto = await dito(P, '.rapidi', -220); x = await P.evaluate("() => document.querySelector('.rapidi').scrollLeft"); atteso(aperto is False and x > 40, f'{n}: la fila dei messaggi rapidi scorre e il menu resta chiuso: menu {aperto}, scorsa di {x}')
            await P.evaluate(SCORRI, 0); await P.wait_for_timeout(200); atteso(await dito(P, sel, -220) is True, f'{n}: lo stesso gesto fuori dalla casella apre ancora il menu')
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
