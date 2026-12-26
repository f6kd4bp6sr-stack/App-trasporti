import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
"""Messaggi: «letto» è solo quello che è passato sullo schermo. Un salto (il proprio invio, il messaggio fissato) non segna letti quelli saltati e un tasto ci riporta;
più di 150 nuovi si trovano tutti; Regia che dà il modulo agli altri non azzera i nuovi di chi l'aveva già; toccare «Messaggi» dentro la chat non riporta ai più vecchi;
leggere in fretta non riempie lo spazio di famiglia di scritture, ma chi legge e chiude lo lascia detto subito."""
VISTI = """() => { const R = document.querySelector('.thread').closest('#fmRegia'), giu = document.querySelector('.compose2').getBoundingClientRect().top,
  su = Math.max((R ? R.querySelector('.fh') : document.querySelector('header')).getBoundingClientRect().bottom, document.querySelector('.chat-t').getBoundingClientRect().bottom);
  return [...document.querySelectorAll('.thread .msg')].filter(m => { const r = m.getBoundingClientRect(); return r.bottom >= su + 12 && r.top <= giu - 12; /* come l'app: chi si affaccia appena non si legge */ }).map(m => m.innerText.replace(/^.*↩.*$/m, '')); }"""
NUM = "() => FM.nonLetti()"
PARTITO = "x => { const m = [...document.querySelectorAll('.thread .msg')].find(e => e.innerText.includes(x)); return !!m && ((m.querySelector('.sp') || {}).innerText || '').includes('✓'); }"
LETTO = "([k, x]) => { const m = FM.messaggi().find(y => y.x.includes(x)); return (((FM.tutti()[k] || {}).lett || {}).tutti || 0) >= m.t; }"
# il tasto coi nuovi che mancano: [quanto sta sotto quello che resta in alto, quanto sta sopra la casella, si tocca davvero lui, copre l'ultimo messaggio]
TASTO = """() => { const g = document.querySelector('[data-a=giu]'), R = document.querySelector('.thread').closest('#fmRegia'); if (!g) return null; const r = g.getBoundingClientRect(), t = document.querySelector('.chat-t'), u = [...document.querySelectorAll('.thread .msg')].pop().getBoundingClientRect(),
  su = Math.max((R ? R.querySelector('.fh') : document.querySelector('header')).getBoundingClientRect().bottom, t.getBoundingClientRect().bottom); return [Math.round(r.top - su), Math.round(document.querySelector('.compose2').getBoundingClientRect().top - r.bottom),
  document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) === g, r.left < u.right && u.left < r.right && r.top < u.bottom && u.top < r.bottom]; }"""
# tiene aperto per due secondi e mezzo il momento tra uno spostamento della pagina e lo sguardo dell'app a che cosa c'è sullo schermo (di solito 120 millesimi): lì può finire una sincronizzazione
TIENI = "() => { const st = window.__st = window.setTimeout; window.setTimeout = (f, ms, ...a) => st(f, ms === 120 ? 2500 : ms, ...a); }"
LASCIA = "() => { window.setTimeout = window.__st; }"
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
        # 0. una chat corta, che sta tutta sullo schermo: si gira il telefono e non scorre niente; se poi arrivano trenta messaggi insieme si parte dal primo di loro
        await manda(R, 'Corto uno', 'Corto due'); await allinea(C); await chat(C); await C.wait_for_timeout(800); await C.evaluate("() => dispatchEvent(new Event('resize'))"); await C.wait_for_timeout(300); await gruppo(R, 'Corta', 30); await allinea(C); await C.wait_for_timeout(200); d = await C.evaluate(DOVE, 'Corta numero 00')
        atteso(bene(d) and d[0] < 130 and await C.evaluate("() => { const n = document.querySelector('.nuovi'); return !!n && n.nextElementSibling.innerText.includes('Corta numero 00'); }"), f'chat corta, trenta messaggi insieme: si parte dal primo: {d}')
        await altrove(C); await R.evaluate("() => { FM.mio().msgs.length = 0; FM.profilo({}); return FM.sync(); }")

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

        # 2 bis. il salto resta dov'è anche se proprio in quel momento finisce una sincronizzazione con altri messaggi (prima si finiva sul primo mai letto)
        await altrove(B); await gruppo(R, 'Salto'); await R.evaluate("() => { FM.fissa(FM.messaggi().find(m => m.x.includes('Salto numero 20')).id); return FM.sync(); }"); await allinea(B); await chat(B); await gruppo(R, 'Durante', 14)
        await B.evaluate(TIENI); await B.evaluate("() => { document.querySelector('.fisso span').click(); return FM.sync(); }"); await B.evaluate(LASCIA); await B.wait_for_timeout(200); d = await B.evaluate(DOVE, 'Salto numero 20')
        atteso(bene(d) and await B.evaluate(DOVE, 'Durante numero 13'), f'il salto al fissato resta dov\'è mentre arrivano altri messaggi: {d}')
        await R.evaluate("() => { FM.fissa(''); return FM.sync(); }"); await B.wait_for_timeout(2500); await allinea(B); await B.evaluate(TORNA); await B.wait_for_timeout(400); await scorri_tutto(B); atteso(await B.evaluate(NUM) == 0, f'e poi si leggono tutti: {await B.evaluate(NUM)}')

        # 2 ter. chi ha risposto saltandone alcuni e scrive ancora: la casella cresce, e se in quel momento ne arriva uno si resta in fondo a vederlo (prima si tornava su, al primo saltato)
        await altrove(B); await gruppo(R, 'Casella'); await allinea(B); await chat(B); await B.fill('#fmTxt', 'La mia risposta'); await B.click('[data-a=invia]'); await finche(B, PARTITO, 'La mia risposta'); await B.wait_for_timeout(400); r = await B.evaluate(NUM); await manda(R, 'Arriva mentre scrive')
        await B.evaluate(TIENI); await B.fill('#fmTxt', 'Un altro messaggio, lungo quanto basta per andare a capo due volte e far crescere la casella di un bel pezzo'); await allinea(B); await B.evaluate(LASCIA); await B.wait_for_timeout(200); d = await B.evaluate(DOVE, 'Arriva mentre scrive')
        atteso(r > 4 and bene(d) and await B.evaluate(NUM) == r, f'scrivendo un messaggio lungo si resta in fondo anche se ne arriva uno: {d}, saltati {r} → {await B.evaluate(NUM)}')
        await B.fill('#fmTxt', ''); await B.wait_for_timeout(2500); await B.evaluate(TORNA); await B.wait_for_timeout(400); await scorri_tutto(B); atteso(await B.evaluate(NUM) == 0, f'e poi si leggono i saltati: {await B.evaluate(NUM)}')

        # 2 quater. l'ultimo messaggio della pagina viene eliminato, il proprio o quello di un altro: si resta in fondo (prima si tornava su, al primo saltato)
        for g, W in (('Tolto', B), ('Ritirato', R)):
            via, resta = f'{g}: questo si elimina', f'{g}: questo resta'; await altrove(B); await gruppo(R, g); await allinea(B); await chat(B)
            for x in (resta, via)[:2 if W is B else 1]: await B.fill('#fmTxt', x); await B.click('[data-a=invia]'); await finche(B, PARTITO, x)
            if W is R: await manda(R, via); await allinea(B)
            await B.wait_for_timeout(400); r = await B.evaluate(NUM); d = await B.evaluate(DOVE, via); atteso(r > 4 and bene(d), f'{g}: in fondo, con altri saltati più su: {d}, saltati {r}')
            if W is B: await B.evaluate(TOCCA, via); await B.click('.azz [data-a=elimina]')
            else: await R.evaluate("x => { FM.eliminaMsg(FM.messaggi().find(m => m.x === x).id); return FM.sync(); }", via); await allinea(B)
            await finche(B, "x => !document.querySelector('.thread').innerText.includes(x)", via); await B.wait_for_timeout(300); d = await B.evaluate(DOVE, resta); atteso(bene(d) and await B.evaluate(NUM) == r, f"{g}: eliminato l'ultimo si resta in fondo: {d}, saltati {r} → {await B.evaluate(NUM)}")
            await B.evaluate(TORNA); await B.wait_for_timeout(400); await scorri_tutto(B); atteso(await B.evaluate(NUM) == 0, f'{g}: e poi si leggono i saltati: {await B.evaluate(NUM)}')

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
