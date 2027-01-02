"""Campanello · nelle app: si attiva dalle Impostazioni o con una riga sopra la casella dei Messaggi, e prima di chiedere il permesso si legge che cosa arriva. Chi dice di no con ✕ non se
lo vede più proporre; chi lo attiva può spegnerlo. Il numero rosso sta anche nel menu ☰. Finché Marco non collega il campanello l'app dice e fa quello che faceva prima."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
SCHEDA = "() => { const c = [...document.querySelectorAll('.card')].find(x => /(Pallino|numero) sull'icona/.test((x.querySelector('h3') || {}).innerText || '')); return c ? [c.innerText.replace(/\\s+/g, ' ').trim(), ...['pallino', 'campanavia'].map(a => (c.querySelector(`[data-a=${a}]`) || {}).innerText || '')] : null; }"
RIGA = """() => { const r = document.querySelector('.ch-inv'); if (!r) return null; const q = e => e.getBoundingClientRect(), s = r.querySelector('span'), R = q(r), t = [...r.querySelectorAll('button')], C = q(document.querySelector('.ch-bar')), F = q(document.querySelector('.compose'));
  return { dice: s.innerText.trim(), alta: R.height, larga: R.width, intera: s.scrollWidth <= s.clientWidth + 1 && t.every(b => q(b).right <= R.right + 1 && q(b).left >= q(s).right - 1), tocco: t.map(b => [Math.round(q(b).width), Math.round(q(b).height)]), nomi: t.map(b => b.getAttribute('aria-label') || b.innerText.trim()), sopra: R.bottom <= F.top + 1 && R.top >= C.top - 1, pagina: document.documentElement.scrollWidth <= innerWidth }; }"""
VOCE = "s => { const b = document.querySelector(s + ' [data-k=messaggi]'), e = b && b.querySelector('.mnum'); return b && [e ? e.innerText : '', b.getAttribute('aria-label') || '', b.innerText.replace(/\\s+/g, ' ').trim()]; }"
async def imp(P): await P.evaluate("apri('imp')"); await P.wait_for_timeout(300); return await P.evaluate(SCHEDA)
async def impM(R): await R.evaluate("() => { const b = document.getElementById('fmMenuBtn'); (b.offsetParent ? b : document.getElementById('mvMenuBtn')).click(); document.querySelector('#fmMenuV [data-k=imp]').click(); }"); await R.wait_for_timeout(350); return await R.evaluate(SCHEDA)
async def pronto(P): await P.evaluate("async () => { if (!(await navigator.serviceWorker.getRegistration())) await navigator.serviceWorker.register('sw.js'); await navigator.serviceWorker.ready; }")
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); T = {}
        for k in 'bcd': T[k] = await persona(b, R, k)
        (B, eB), (C, eC), (D, eD) = (T[k] for k in 'bcd'); await allinea(R, B, C, D, R)
        for P in (R, B, C, D): await pronto(P)
        LIMITI = "() => { document.querySelector('[data-a=usa]').click(); const g = document.querySelector('.gd'); g.querySelector('[data-gt=limiti]').click(); const o = [0, 1, 2, 3].map(i => { const q = () => document.querySelector(`.gd [data-ga=f${i}]`), x = q().innerText; q().click(); return [x, document.querySelector('.gd-di').innerText].map(y => y.replace(/\\s+/g, ' ').trim()); }); document.querySelector('[data-a=usa]').click(); return o; }"

        # 1. finché Marco non collega il campanello tutto è come prima: le Impostazioni, la chat, i «Limiti», «Cosa vede Regia»
        await manda(R, 'Buongiorno'); await allinea(B); t = await imp(B); atteso('non manda notifiche' in t[0] and 'non cambia da solo' in t[0] and t[1] == 'Attiva il pallino' and not t[2], f'senza campanello la scheda è quella di prima: {t}')
        await chat(B); await B.wait_for_timeout(300); atteso(await B.evaluate(RIGA) is None, 'senza campanello nella chat non si propone niente'); lim = await B.evaluate(LIMITI); atteso(lim[2][0].endswith('Nessun avviso') and 'non cambia da solo' in lim[3][1], f'i «Limiti» di prima: {lim}')
        await B.evaluate("apri('guida')"); await B.wait_for_timeout(300); g = await B.inner_text('#main, main, body'); atteso('Ad app chiusa, niente' in g and 'Cloudflare' not in g, 'la guida di prima')
        # chi aveva già il numero semplice
        await D.evaluate("() => FM.attivaPallino()"); t = await imp(D); atteso(t[0].startswith("🔴 Pallino sull'icona Attivo") and 'non arrivano notifiche' in t[0] and not t[1] and not t[2], f'il numero semplice, come prima: {t}')

        # 2. collegato: le Impostazioni dicono che cosa arriva, prima di chiedere il permesso
        await collega(b, R); await allinea(B, C, D); t = await imp(B)
        atteso(t[0].startswith("🔔 Avvisi e numero sull'icona") and 'ad app chiusa' in t[0] and all(x in t[0] for x in ('qualcuno scrive', 'ti invita', 'chiama tutti', 'dice chi scrive, non il messaggio', 'la frase scelta')) and 'senza nome' not in t[0] and 'non manda notifiche' not in t[0] and 'non cambia da solo' not in t[0] and t[1] == 'Attiva gli avvisi' and not t[2], f'col campanello si legge che arriva un avviso, e quale: {t}')
        t = await imp(D); atteso('dice chi scrive, non il messaggio' in t[0] and 'la frase scelta' in t[0] and 'ad app chiusa' in t[0].lower() and t[1] == 'Attiva gli avvisi' and not t[2], f'chi ha già il numero semplice può aggiungere l\'avviso: {t}')
        atteso(await B.evaluate("() => _push.chieste") == 0 and await D.evaluate("() => [_push.chieste, _push.iscritte]") == [1, 0], 'collegato a metà visita: nessuno viene iscritto né disturbato (alla prossima apertura: campanello_da_se_t)')

        # 3. Messaggi: una riga sola sopra la casella, che si legge intera su tutti i telefoni; i tasti si prendono col dito
        for nome, m in list(TELEFONI.items()) + [('stretto', (320, 568, 20, 0))]:
            await schermo(B, *m); await chat(B); await B.wait_for_timeout(300); r = await B.evaluate(RIGA)
            atteso(r and r['alta'] <= 52 and r['intera'] and r['sopra'] and r['pagina'] and all(w >= 44 and h >= 40 for w, h in r['tocco']), f'{nome}: la riga sta in una riga, intera, sopra la casella: {r}')
        atteso(r['nomi'][0] == 'Attiva' and len(r['nomi']) == 2 and len(r['nomi'][1]) > 3 and 'icona' in r['dice'], f'dice che cosa si attiva; anche la ✕ ha un nome: {r}'); await schermo(B, *TELEFONI['telefono b'])
        # mentre si risponde o si propone lascia il posto
        await B.click('.thread .msg'); await B.click('[data-a=rispondi]'); await B.wait_for_timeout(150); atteso(await B.evaluate(RIGA) is None and 'Buongiorno' in await B.inner_text('.ch-bar'), 'mentre si risponde c\'è la riga della risposta'); await B.click('[data-a=annulla]'); await B.wait_for_timeout(150)
        await B.click('[data-a=formProp]'); await B.wait_for_timeout(150); atteso(await B.evaluate(RIGA) is None, 'mentre si propone una cena non c\'è'); await B.click('[data-a=formChiudi]'); await B.wait_for_timeout(150); atteso(await B.evaluate(RIGA) is not None, 'poi torna')

        # 4. «Attiva»: il permesso si chiede nel tocco, il telefono è iscritto, la riga sparisce; quello che si stava scrivendo resta
        await B.fill('#fmTxt', 'mezza frase'); await B.click('.ch-inv [data-a=pallino]'); atteso(await finche(B, "() => FM.campanello.acceso() && !document.querySelector('.ch-inv')", None, 6000), f'attivato dalla chat: {await B.evaluate(RIGA)}')
        atteso(await B.evaluate("() => [_push.chieste, _push.colTocco, _push.iscritte]") == [1, 1, 1] and await B.input_value('#fmTxt') == 'mezza frase' and await B.evaluate("() => _pal.length > 0"), f'chiesto una volta, dentro il tocco: {await B.evaluate("() => [_push, _pal]")}')
        await B.fill('#fmTxt', ''); await allinea(B, R); await altrove(B); await suonate(); await manda(R, 'Chi porta il pane?'); await R.wait_for_timeout(400); atteso((await suonate(B))[0], 'e suona')
        t = await imp(B); atteso(t[0].startswith("🔔 Avvisi e numero sull'icona Attivi") and 'ad app chiusa' in t[0] and 'dice chi scrive, non il messaggio' in t[0] and 'la frase scelta' in t[0] and not t[1] and t[2] == 'Spegni gli avvisi', f'attivo: lo dice, e si può spegnere: {t}')

        # 5. permesso negato: lo dice lì, con dove si dà, e il tasto resta; ✕ la toglie per sempre, ma nelle Impostazioni c'è ancora
        await C.evaluate("() => { localStorage._rispondi = 'denied'; }"); await schermo(C, *TELEFONI['telefono a']); await chat(C); await C.click('.ch-inv [data-a=pallino]'); await C.wait_for_timeout(400); r = await C.evaluate(RIGA)
        atteso(r and all(x in r['dice'] for x in ('permesso non concesso', 'non lo chiede più', 'Impostazioni dell\'iPhone', 'Consenti notifiche')) and r['intera'] and r['sopra'] and await C.evaluate("() => document.querySelector('.ch-inv [role=status]')?.textContent.length > 10") and await C.evaluate("() => _pal.length") == 0, f'permesso negato: lo dice intero: {r}')
        await C.click('.ch-inv [data-a=noCampana]'); await C.wait_for_timeout(200); atteso(await C.evaluate(RIGA) is None, '✕ la toglie'); await allinea(C); await C.reload(); await C.wait_for_timeout(1300); await C.evaluate(TOGLI); await chat(C); await C.wait_for_timeout(300); atteso(await C.evaluate(RIGA) is None, 'e non torna più')
        t = await imp(C); atteso(t[1] == 'Attiva gli avvisi', f'dalle Impostazioni si può ancora: {t}'); await C.click('[data-a=pallino]'); await C.wait_for_timeout(400); t = await C.evaluate(SCHEDA); atteso('permesso non concesso' in t[0] and t[1], f'l\'errore si legge nella scheda del pallino: {t}')

        # 6. dal numero semplice all'avviso e ritorno: nessuna domanda in più; spento, resta il numero semplice
        await imp(D); await D.click('[data-a=pallino]'); atteso(await finche(D, "() => FM.campanello.acceso()", None, 6000), 'aggiunto l\'avviso'); await D.wait_for_timeout(300); atteso(await D.evaluate("() => _push.iscritte") == 1 and (await D.evaluate(SCHEDA))[2] == 'Spegni gli avvisi', f'{await D.evaluate("() => _push")}')
        await allinea(D, R); await suonate(); await D.click('[data-a=campanavia]'); atteso(await finche(D, "() => !FM.campanello.acceso()", None, 4000), 'spento'); await D.wait_for_timeout(300); t = await D.evaluate(SCHEDA); atteso(t[1] and not t[2] and await D.evaluate("() => !localStorage._push && FM.badgeOk()"), f'spento: l\'iscrizione non c\'è più, il numero semplice resta: {t}')
        await allinea(D, R); await manda(R, 'E il vino?'); await R.wait_for_timeout(400); v = await suonate(D, B); atteso(not v[0] and v[1], f'a chi ha spento non arriva più niente, agli altri sì: {v}'); await chat(D); await D.wait_for_timeout(300); atteso(await D.evaluate(RIGA) is None, 'chi l\'ha spento non se lo vede riproporre nella chat')

        # la cifra bianca si legge sul rosso, nel menu e nella barra delle due app
        LUCE = "s => { const e = document.querySelector(s); if (!e) return 0; const [f, t] = ['backgroundColor', 'color'].map(k => { const [r, g, b] = getComputedStyle(e)[k].match(/[\\d.]+/g).map(x => { x /= 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; }); return Math.round((Math.max(f, t) + .05) / (Math.min(f, t) + .05) * 100) / 100; }"
        # 7. il numero rosso nel menu ☰: le due app, letto anche ad alta voce; senza niente da leggere non c'è
        await allinea(B); n = await B.evaluate("() => FM.nonLetti()"); await B.click('#menuBtn'); await B.wait_for_timeout(300); v = await B.evaluate(VOCE, '#menuV'); atteso(n == 2 and v[0] == '2' and v[1] == 'Messaggi, 2 da leggere' and '(' not in v[2], f'Family: il numero nel menu: {n} {v}')
        await manda(R, 'Uno', 'Due'); await allinea(B); await B.wait_for_timeout(200); v = await B.evaluate(VOCE, '#menuV'); atteso(v[0] == '4', f'e sale col menu aperto: {v}'); luce = [await B.evaluate(LUCE, s) for s in ('#menuV .mnum', 'nav [data-k=messaggi] em')]; atteso(min(luce) >= 4.5, f'Family: il numero si legge: {luce}'); await B.evaluate("chiudiMenu()"); await chat(B); await B.wait_for_timeout(900); await B.click('#menuBtn'); await B.wait_for_timeout(200); v = await B.evaluate(VOCE, '#menuV'); atteso(v[0] == '' and v[1] == '', f'letti tutti, niente numero: {v}'); await B.evaluate("chiudiMenu()")
        await scrive(B, [[f'mm{i}', 0, f'Messaggio {i}'] for i in range(105)]); await allinea(R); await R.click('#fmTab [data-t=calendario]'); await R.click('#fmMenuBtn'); await R.wait_for_timeout(300); v = await R.evaluate(VOCE, '#fmMenuV'); atteso(v[0] == '99+' and v[1] == f"Messaggi, {await R.evaluate('() => FM.nonLetti()')} da leggere", f'Marco: il numero nel menu, anche quando sono tanti: {v}'); luce = [await R.evaluate(LUCE, s) for s in ('#fmMenuV .mnum', '#fmN')]; atteso(min(luce) >= 4.5, f'Marco: il numero si legge: {luce}'); await R.evaluate("document.querySelector('#fmMenuBtn').click()")

        # 8. l'app di Marco: la stessa scheda e la stessa riga
        t = await impM(R); atteso('Muoviti' in t[0] and 'dice chi scrive, non il messaggio' in t[0] and t[1] == 'Attiva gli avvisi', f'Marco: {t}'); await chat(R); await R.wait_for_timeout(300); r = await R.evaluate(RIGA); atteso(r and r['intera'] and r['alta'] <= 52, f'Marco: la riga nei Messaggi: {r}')
        await R.click('.ch-inv [data-a=pallino]'); atteso(await finche(R, "() => FM.campanello.acceso() && !document.querySelector('.ch-inv')", None, 6000), 'Marco: attivato dalla chat'); t = await impM(R); atteso(t[2] == 'Spegni gli avvisi', f'Marco: {t}'); await R.wait_for_timeout(500); await R.click('#fmCorpo [data-a=campanavia]'); atteso(await finche(R, "() => !FM.campanello.acceso()", None, 4000), 'Marco: spento')

        # 9. i testi che cambiano col campanello: «Limiti», la guida (che cosa passa da fuori)
        await chat(B); await B.wait_for_timeout(200); lim = await B.evaluate(LIMITI); atteso(len(lim) == 4 and lim[2][0].endswith('Avviso con il nome') and all(x in lim[2][1] for x in ('chi scrive', 'non il testo', '«🔔 Chiama tutti»', 'sopra la casella', 'frasi pronte')) and 'all\'apertura' in lim[3][1] and 'non cambia da solo' not in lim[3][1] and all(20 < len(x[1]) < 88 for x in lim), f'i «Limiti» col campanello: {lim}')
        await B.evaluate("apri('guida')"); await B.wait_for_timeout(300); g = ' '.join((await B.inner_text('#main, main, body')).split()); atteso('Ad app chiusa, niente' not in g and 'Cloudflare' in g and 'Apple' in g and 'da quale sito' in g, f'la guida dice da dove passa l\'avviso e che Regia vede chi l\'ha attivato: {g[g.find("Cosa vede"):][:700]}')
        print('errori', eR, eB, eC, eD); await b.close()
asyncio.run(main())
