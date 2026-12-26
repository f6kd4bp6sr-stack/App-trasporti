import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
"""Messaggi: «letto» è solo quello che è passato sullo schermo. Un salto (il proprio invio, il messaggio fissato) non segna letti quelli saltati e un tasto ci riporta;
più di 150 nuovi si trovano tutti; Regia che dà il modulo agli altri non azzera i nuovi di chi l'aveva già; toccare «Messaggi» dentro la chat non riporta ai più vecchi;
leggere in fretta non riempie lo spazio di famiglia di scritture, ma chi legge e chiude lo lascia detto subito."""
VISTI = """() => { const R = document.querySelector('.thread').closest('#fmRegia'), giu = document.querySelector('.compose2').getBoundingClientRect().top,
  su = Math.max((R ? R.querySelector('.fh') : document.querySelector('header')).getBoundingClientRect().bottom, document.querySelector('.chat-t').getBoundingClientRect().bottom);
  return [...document.querySelectorAll('.thread .msg')].filter(m => { const r = m.getBoundingClientRect(); return r.bottom > su && r.top < giu; }).map(m => m.innerText.replace(/^.*↩.*$/m, '')); }"""
NUM = "() => FM.nonLetti()"
PARTITO = "x => { const m = [...document.querySelectorAll('.thread .msg')].find(e => e.innerText.includes(x)); return !!m && ((m.querySelector('.sp') || {}).innerText || '').includes('✓'); }"
LETTO = "([k, x]) => { const m = FM.messaggi().find(y => y.x.includes(x)); return (((FM.tutti()[k] || {}).lett || {}).tutti || 0) >= m.t; }"
# il tasto coi nuovi che mancano: [quanto sta sotto quello che resta in alto, quanto sta sopra la casella, si tocca davvero lui, copre l'ultimo messaggio]
TASTO = """() => { const g = document.querySelector('[data-a=giu]'), R = document.querySelector('.thread').closest('#fmRegia'); if (!g) return null; const r = g.getBoundingClientRect(), t = document.querySelector('.chat-t'), u = [...document.querySelectorAll('.thread .msg')].pop().getBoundingClientRect(),
  su = Math.max((R ? R.querySelector('.fh') : document.querySelector('header')).getBoundingClientRect().bottom, t.getBoundingClientRect().bottom); return [Math.round(r.top - su), Math.round(document.querySelector('.compose2').getBoundingClientRect().top - r.bottom),
  document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) === g, r.left < u.right && u.left < r.right && r.top < u.bottom && u.top < r.bottom]; }"""
TORNA = "() => { const g = document.querySelector('[data-a=giu]'); if (g) g.click(); }"
async def gruppo(W, nome, n=25): await manda(W, *[f'{nome} numero {i:02d}: una riga per riempire' for i in range(n)])
async def visti(P, nome): return {int(m) for t in await P.evaluate(VISTI) for m in re.findall(nome + r' numero (\d\d)', t)}
async def scorri_tutto(P):
    """giù un pezzo per volta, come chi legge"""
    for _ in range(40):
        y = await P.evaluate(QUANTO); await P.evaluate(SCORRI, y + 320); await P.wait_for_timeout(150)
        if await P.evaluate(QUANTO) == y: break
    await P.wait_for_timeout(150)
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c')
        await scrive(R, [[f'v{i}', 3000 - i * 20, f'Di prima {i}: una riga qualsiasi'] for i in range(40)]); await allinea(R, B, C)

        # 1. chi risponde a uno dei primi messaggi nuovi vede il suo, e quelli che non ha ancora visto restano nuovi (per lui e per chi li ha scritti)
        for n, P, W, k in (('Family', B, R, 'b'), ('Muoviti', R, B, 'r')):
            g, mia, ora = 'Giro' + n, f'Va bene per la due, {n}', f'Arrivato adesso, {n}'; await altrove(P); await gruppo(W, g); await allinea(P); await chat(P); v = await visti(P, g)
            await P.evaluate(TOCCA, f'{g} numero 02'); await P.wait_for_timeout(200); v |= await visti(P, g); await P.click('.azz [data-a=rispondi]'); await P.wait_for_timeout(200); v |= await visti(P, g)
            await P.fill('#fmTxt', mia); await P.click('[data-a=invia]'); await finche(P, PARTITO, mia); await P.wait_for_timeout(300); v |= await visti(P, g); r = await P.evaluate(NUM); d = await P.evaluate(DOVE, mia)
            atteso(bene(d), f'{n}: dopo l\'invio si vede il proprio messaggio: {d}'); atteso(r > 4 and abs(r - (25 - len(v))) <= 1, f'{n}: quelli saltati restano da leggere: {r}, mai visti {25 - len(v)}')
            t = await P.evaluate(GIU); atteso(t == f'↑ {r} nuovi', f'{n}: un tasto dice quanti e da che parte: {t!r}')
            for w, h in ((0, 0), (844, 390), (320, 568)): # anche di traverso e sul telefono più piccolo il tasto è in vista e non copre il messaggio appena scritto
                m = P.viewport_size
                if w: await P.set_viewport_size({'width': w, 'height': h}); await P.wait_for_timeout(250); await P.evaluate(SCORRI, -1); await P.wait_for_timeout(250)
                q = await P.evaluate(TASTO); atteso(q and q[0] >= 0 and q[1] >= 0 and q[2] and not q[3], f'{n} {w or "telefono"}: «↑ nuovi» si vede e non copre l\'ultimo messaggio: {q}')
                if w: await P.set_viewport_size(m); await P.wait_for_timeout(250); await P.evaluate(SCORRI, -1); await P.wait_for_timeout(250)
            primo = min(set(range(25)) - v); await allinea(P, W); atteso(await W.evaluate(LETTO, [k, f'{g} numero {primo:02d}']) is False, f'{n}: chi li ha scritti non li vede letti')
            # scrivendo ancora, e quando ne arriva un altro, si resta in fondo: non si viene riportati in alto
            await P.fill('#fmTxt', 'Un altro messaggio, lungo quanto basta per andare a capo due volte e far crescere la casella di un bel pezzo'); await P.wait_for_timeout(200); d = await P.evaluate(DOVE, mia); atteso(bene(d), f'{n}: scrivendo si resta in fondo: {d}')
            await P.fill('#fmTxt', ''); await manda(W, ora); await allinea(P); await P.wait_for_timeout(250); d = await P.evaluate(DOVE, ora); atteso(bene(d) and await P.evaluate(NUM) == r, f'{n}: il messaggio che arriva si vede, e gli altri restano da leggere: {d} {await P.evaluate(NUM)}')
            # il tasto riporta al primo saltato, sotto la riga «Nuovi messaggi»; letti anche quelli, non resta niente
            await P.evaluate(TORNA); await P.wait_for_timeout(500); d = await P.evaluate(DOVE, f'{g} numero {primo:02d}'); atteso(bene(d) and d[0] < 130, f'{n}: il tasto porta al primo non visto: {d}')
            atteso(await P.evaluate("x => { const n = document.querySelector('.nuovi'); return !!n && n.nextElementSibling.innerText.includes(x); }", f'{g} numero {primo:02d}'), f'{n}: preceduto da «Nuovi messaggi»')
            await scorri_tutto(P); atteso(await P.evaluate(NUM) == 0 and await P.evaluate(GIU) == '', f'{n}: scorsi anche quelli, non resta niente: {await P.evaluate(NUM)} {await P.evaluate(GIU)!r}')
            await allinea(P, W); atteso(await W.evaluate(LETTO, [k, ora]), f'{n}: e adesso chi li ha scritti li vede letti')

        # 2. toccando il messaggio fissato si salta più avanti: quelli in mezzo restano da leggere
        await altrove(B); await gruppo(R, 'Fisso'); await R.evaluate("() => { FM.fissa(FM.messaggi().find(m => m.x.includes('Fisso numero 20')).id); return FM.sync(); }"); await allinea(B); await chat(B); v = await visti(B, 'Fisso')
        await B.click('.fisso span'); await B.wait_for_timeout(1100); d = await B.evaluate(DOVE, 'Fisso numero 20'); v |= await visti(B, 'Fisso'); r = await B.evaluate(NUM)
        atteso(bene(d) and r > 2 and abs(r - (25 - len(v))) <= 1, f'dal fissato al suo messaggio, senza segnare letti quelli in mezzo: {d}, {r} da leggere, mai visti {25 - len(v)}')
        await R.evaluate("() => { FM.fissa(''); return FM.sync(); }"); await allinea(B); await B.evaluate(TORNA); await B.wait_for_timeout(400); await scorri_tutto(B); atteso(await B.evaluate(NUM) == 0, f'poi si leggono tutti: {await B.evaluate(NUM)}')

        # 3. più di 150 nuovi (dopo le vacanze): si parte dal primo, nessuno sparisce; quelli già vecchi stanno dietro «Mostra i … precedenti»
        await R.evaluate("() => { const m = FM.mio(), t = Date.now(); for (let i = 0; i < 200; i++) m.msgs.push({ id: 'n' + i, t: t + i, a: 'tutti', x: 'Vacanza ' + i + '.' }); FM.profilo({}); return FM.sync(); }"); await allinea(C)
        tot = await C.evaluate(NUM); await chat(C); await C.wait_for_timeout(300); r = await C.evaluate(NUM); d = await C.evaluate(DOVE, 'GiroFamily numero 00'); n = len(await C.evaluate(VISTI))
        atteso(tot > 250 and bene(d) and d[0] < 130, f'{tot} da leggere: si apre dal primo di tutti: {d}'); atteso(abs(tot - r - n) <= 2, f'e risultano letti solo quelli sullo schermo: {tot} → {r}, sullo schermo {n}')
        t = await C.evaluate("() => (document.querySelector('[data-a=precedenti]') || {}).innerText"); atteso(t == 'Mostra i 40 messaggi precedenti', f'quelli già vecchi restano dietro il loro tasto: {t!r}')

        # 4. Regia dà la chat anche agli altri con «tutti»: chi l'aveva già tiene i suoi messaggi da leggere
        await altrove(B); await gruppo(R, 'Avviso', 3); await allinea(B); prima = await B.evaluate(NUM); await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=ampliamenti]'); await R.wait_for_timeout(700)
        await R.click('#fmCorpo [data-mod=messaggi][data-per="*"]'); await R.wait_for_timeout(200); await allinea(R, B); atteso(prima >= 3 and await B.evaluate(NUM) == prima, f'«tutti» in Regia non tocca chi ha già la chat: {prima} → {await B.evaluate(NUM)}')
        await R.evaluate("() => { FM.assegnaModuli('b', ['messaggi', 'turni']); return FM.sync(); }"); await allinea(B); atteso(await B.evaluate(NUM) == prima and await B.evaluate("FM.moduliAttivi('b').includes('turni')"), f'e nemmeno un altro modulo dato alla stessa persona: {await B.evaluate(NUM)}')

        # 5. «Messaggi» toccato quando si è già nella chat: si resta agli ultimi messaggi (o si va al primo nuovo), e la bozza c'è ancora
        for n, P, W, tasto in (('Family', B, R, '#nav [data-k=messaggi]'), ('Muoviti', R, B, '#fmTab [data-t=messaggi]')):
            await chat(P); await scorri_tutto(P); await P.fill('#fmTxt', 'una bozza'); u = await P.evaluate("() => [...document.querySelectorAll('.thread .msg')].pop().innerText.slice(0, 30)")
            await P.click(tasto); await P.wait_for_timeout(500); d = await P.evaluate(DOVE, u.split('\n')[0]); q = await P.evaluate("() => { const S = document.querySelector('.thread').closest('#fmRegia') || document.scrollingElement; return S.scrollHeight - S.scrollTop - S.clientHeight; }")
            atteso(q < 80 and await P.input_value('#fmTxt') == 'una bozza', f'{n}: toccando di nuovo «Messaggi» si resta in fondo, con la bozza: mancano {q} punti'); await P.fill('#fmTxt', '')

        # 6. leggere tanti messaggi non fa una scrittura per schermata; mettendo via l'app quello che si è letto parte subito
        await altrove(B); await gruppo(R, 'Lungo', 60); await allinea(B); await B.wait_for_timeout(900); SCRITTE = []; B.on('request', lambda q: SCRITTE.append(1) if q.method == 'PATCH' else None); await chat(B)
        for _ in range(6): await B.evaluate("() => { const S = document.scrollingElement; S.scrollTop += 380; }"); await B.wait_for_timeout(900)
        n = len(SCRITTE); r = await B.evaluate(NUM); atteso(n <= 2 and 0 < r < 45, f'sei schermate lette in sei secondi: {n} scritture, {r} ancora da leggere')
        await B.evaluate("() => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => true }); document.dispatchEvent(new Event('visibilitychange')); }"); await B.wait_for_timeout(500); L = await B.evaluate("FM.mio().lett.tutti"); await allinea(R)
        atteso(await R.evaluate("t => FM.tutti().b.lett.tutti === t", L), 'messa via l\'app, chi ha scritto sa subito fin dove si è letto')

        # 7. una lettera fatta ripartire da zero trova la chat come chi riceve il modulo oggi: la storia c'è tutta, ma non è «da leggere»
        await R.evaluate("() => FM.azzeraIngresso('c')"); await C.context.close(); C, eC2 = await persona(b, R, 'c'); await allinea(C); q = await C.evaluate("FM.messaggi().length"); n = await C.evaluate(NUM)
        await manda(R, 'Bentornato'); await allinea(C); m = await C.evaluate(NUM); atteso(q > 200 and n == 0 and m == 1, f'ripartita da zero: {q} messaggi in chat, {n} da leggere; dopo uno nuovo {m}')
        print('errori', eR, eB, eC, eC2); await b.close()
asyncio.run(main())
