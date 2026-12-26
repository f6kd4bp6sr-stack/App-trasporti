import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
"""Messaggi: una correzione o una risposta lasciate a metà si ritrovano (cambiando pagina, chiudendo l'app) e non si perdono per un tocco; mentre si scrive la pagina
sta ferma, tranne quando la casella cambia altezza."""
CASELLA = "() => [document.querySelector('#fmTxt').value, (document.querySelector('.cbar') || {}).innerText || '']"
async def riapri(P):
    await P.reload(); await P.wait_for_timeout(1300); await P.evaluate(TOGLI); await P.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b')
        await manda(B, 'Ci vediamo alle otto'); await manda(R, 'Porto io il pane'); await manda(B, 'Secondo mio'); await allinea(R, B, R)

        # 1. una correzione a metà: si cambia pagina o si chiude l'app, e si ritrova; dice quale messaggio si stava correggendo
        for n, P, mio in (('Family', B, 'Ci vediamo alle otto'), ('Muoviti', R, 'Porto io il pane')):
            nuovo = mio + ', davanti alla stazione'; await chat(P); await P.evaluate(TOCCA, mio); await P.click('.azz [data-a=modifica]'); await P.fill('#fmTxt', nuovo); await altrove(P); await chat(P); v = await P.evaluate(CASELLA)
            atteso(v[0] == nuovo and 'Modifica' in v[1] and mio in v[1], f'{n}: cambiata pagina, la correzione è ancora lì, col messaggio che si corregge: {v}')
            await riapri(P); await chat(P); v = await P.evaluate(CASELLA); atteso(v[0] == nuovo and 'Modifica' in v[1], f'{n}: anche chiudendo l\'app: {v}')
            await P.click('[data-a=invia]'); await P.wait_for_timeout(200); q = await P.evaluate("x => FM.messaggi().filter(m => m.x.startsWith(x)).map(m => m.x)", mio); await altrove(P); await chat(P); v = await P.evaluate(CASELLA)
            atteso(q == [nuovo] and v == ['', ''], f'{n}: salvata, il messaggio è corretto e non torna più nella casella: {q} {v}')

        # 2. toccando «Rispondi» o «Modifica» su un altro messaggio con una correzione a metà, prima lo chiede
        await B.evaluate("() => { window._c = []; window._si = false; window.confirm = t => { window._c.push(t); return window._si; }; }"); await chat(B); await B.fill('#fmTxt', 'bozza di prima')
        for altro, tasto in (('Porto io il pane', 'rispondi'), ('Secondo mio', 'modifica')):
            await B.evaluate("() => { window._c = []; window._si = false; }"); await B.evaluate(TOCCA, 'Ci vediamo alle otto'); await B.click('.azz [data-a=modifica]'); await B.fill('#fmTxt', 'Ci vediamo alle nove'); await B.evaluate(TOCCA, altro); await B.click(f'.azz [data-a={tasto}]'); await B.wait_for_timeout(150); v = await B.evaluate(CASELLA)
            atteso(await B.evaluate("window._c.length") == 1 and v[0] == 'Ci vediamo alle nove' and 'Ci vediamo' in v[1], f'{tasto}: «no» lascia la correzione com\'era: {v}')
            await B.evaluate("() => { window._si = true; }"); await B.evaluate(TOCCA, altro) if await B.locator('.azz').count() == 0 else None; await B.click(f'.azz [data-a={tasto}]'); await B.wait_for_timeout(150); v = await B.evaluate(CASELLA)
            atteso(v[0] == ('bozza di prima' if tasto == 'rispondi' else 'Secondo mio') and altro in v[1], f'{tasto}: «sì» passa all\'altro messaggio: {v}'); await B.click('[data-a=annulla]'); await B.wait_for_timeout(100)
        # niente domande se non si è cambiato niente; e ✕ la lascia perdere davvero
        await B.evaluate("() => { window._c = []; }"); await B.evaluate(TOCCA, 'Ci vediamo alle otto'); await B.click('.azz [data-a=modifica]'); await B.evaluate(TOCCA, 'Porto io il pane'); await B.click('.azz [data-a=rispondi]'); await B.wait_for_timeout(100); v = await B.evaluate(CASELLA); atteso(await B.evaluate("window._c.length") == 0 and v[0] == 'bozza di prima' and 'Porto io' in v[1], f'testo non toccato: nessuna domanda: {v}')
        await B.evaluate(TOCCA, 'Ci vediamo alle otto'); await B.click('.azz [data-a=modifica]'); await B.fill('#fmTxt', 'da buttare'); await B.click('[data-a=annulla]'); await altrove(B); await chat(B); v = await B.evaluate(CASELLA); atteso(v[0] == 'bozza di prima' and 'Modifica' not in v[1] and 'Porto io il pane' in v[1], f'annullata con ✕ non ritorna, e c\'è di nuovo la risposta che si stava scrivendo: {v}')

        # 3. una risposta a metà si ritrova col messaggio a cui si rispondeva, e parte verso quello
        await B.evaluate(TOCCA, 'Porto io il pane'); await B.click('.azz [data-a=rispondi]'); await B.fill('#fmTxt', 'Allora io porto il vino'); await altrove(B); await chat(B); v = await B.evaluate(CASELLA); atteso(v[0] == 'Allora io porto il vino' and 'Porto io il pane' in v[1], f'la risposta a metà ha ancora la sua citazione: {v}')
        await riapri(B); await chat(B); v = await B.evaluate(CASELLA); atteso(v[0] == 'Allora io porto il vino' and 'Porto io il pane' in v[1], f'anche chiudendo l\'app: {v}'); await B.click('[data-a=invia]'); await B.wait_for_timeout(200)
        atteso(await B.evaluate("() => { const l = FM.messaggi(), m = l.find(x => x.x === 'Allora io porto il vino'); return !!m && ((l.find(x => x.id === m.r) || {}).x || '').startsWith('Porto io il pane'); }"), 'e parte come risposta a quel messaggio')
        await B.fill('#fmTxt', 'solo una bozza'); await altrove(B); await chat(B); v = await B.evaluate(CASELLA); atteso(v == ['solo una bozza', ''], f'una bozza senza risposta resta senza: {v}')

        # 4. il messaggio che si correggeva viene eliminato da un altro proprio telefono: né la correzione né la bozza di prima si perdono
        await B.evaluate(TOCCA, 'Secondo mio'); await B.click('.azz [data-a=modifica]'); await B.fill('#fmTxt', 'Secondo mio, molto meglio'); await altrove(B); await B.evaluate("() => FM.eliminaMsg(FM.messaggi().find(m => m.x === 'Secondo mio').id)"); await chat(B); v = await B.evaluate(CASELLA)
        atteso('solo una bozza' in v[0] and 'Secondo mio, molto meglio' in v[0] and v[1] == '', f'il testo resta nella casella, come messaggio nuovo: {v}'); await B.fill('#fmTxt', '')

        # 5. scrivendo, la pagina non si muove finché la casella resta alta uguale (sull'iPhone ogni scorrimento fa saltare la tastiera); se cresce, si resta in fondo
        await scrive(R, [[f'v{i}', 3000 - i * 20, f'Di prima {i}: una riga qualsiasi per riempire'] for i in range(40)]); await allinea(R, B)
        for n, P in (('Family', B), ('Muoviti', R)):
            await chat(P); await P.click('#fmTxt'); await P.wait_for_timeout(300)
            await P.evaluate("""() => { const S = document.querySelector('.thread').closest('#fmRegia') || document.scrollingElement; window._S = S; window._n = 0; const di = S === document.scrollingElement ? document : S; di.addEventListener('scroll', () => { window._n++; });
              for (const k of ['scrollTo', 'scrollIntoView']) { const o = Element.prototype[k]; Element.prototype[k] = function (...a) { window._n++; return o.apply(this, a); }; } }""")
            await P.keyboard.type('ciao, arrivo'); await P.wait_for_timeout(250); a = await P.evaluate("window._n"); await P.fill('#fmTxt', 'Una frase abbastanza lunga da stare su tre righe della casella, così si vede se cambia qualcosa mentre si continua'); await P.wait_for_timeout(250)
            fondo = "() => Math.round(window._S.scrollHeight - window._S.scrollTop - window._S.clientHeight)"; f1 = await P.evaluate(fondo); await P.evaluate("() => { window._n = 0; const t = document.querySelector('#fmTxt'); t.focus(); t.setSelectionRange(t.value.length, t.value.length); }"); await P.wait_for_timeout(150); await P.evaluate("() => { window._n = 0; }")
            await P.keyboard.type(' a s'); await P.wait_for_timeout(250); c = await P.evaluate("window._n"); f2 = await P.evaluate(fondo)
            atteso(a == 0 and c == 0, f'{n}: scrivendo senza andare a capo la pagina non si muove: {a} volte con una riga, {c} con tre'); atteso(f1 <= 1 and f2 <= 1, f'{n}: e quando la casella cresce si resta in fondo: {f1} {f2}')
        print('errori', eR, eB); await b.close()
asyncio.run(main())
