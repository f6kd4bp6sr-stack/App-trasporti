"""Campanello · si propone da sé (1/1/2027, scelto da Marco). Il permesso per gli avvisi l'iPhone lo dà solo dopo un tocco: perciò alla prima apertura, una volta, l'app lo chiede con
una finestra che dice che cosa arriva. «Attiva» chiede il permesso dentro il tocco; «No, grazie» non lo fa chiedere più; chiusa senza rispondere torna il giorno dopo. Non compare
finché Marco non collega il campanello, né a metà di quello che si sta facendo: aspetta che si smetta di scrivere, che il menu sia chiuso, che l'app sia sbloccata.
(Chi il permesso l'aveva già dato: campanello_da_se_gia_t.)"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
exec(open(os.path.join(QUI, 'leggibile.py'), encoding='utf-8').read())
SCHEDA = "() => { const c = [...document.querySelectorAll('.card')].find(x => /(Pallino|numero) sull'icona/.test((x.querySelector('h3') || {}).innerText || '')); return c ? [c.innerText.replace(/\\s+/g, ' ').trim(), ...['pallino', 'campanavia'].map(a => (c.querySelector(`[data-a=${a}]`) || {}).innerText || '')] : null; }"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); T = {}
        for k in 'bce': T[k] = await persona(b, R, k)
        (B, eB), (C, eC), (E, eE) = (T[k] for k in 'bce'); await allinea(R, B, C, E, R)
        for P in (R, B, C, E): await pronto(P)
        async def riapre(P): await riaperta(P); await P.evaluate(TOGLI)

        # 1. finché Marco non collega il campanello non si propone niente
        await riapre(B); atteso(await niente(B) and await B.evaluate(PERMESSO) == [0, 0, 0, 0], 'senza campanello nessuna proposta')

        # 2. collegato mentre l'app è aperta: niente finestre a metà di quello che si sta facendo
        await collega(b, R); await allinea(B, C, E); atteso(await niente(B) and await niente(C, 50) and await niente(E, 50), 'a metà visita non compare niente')

        # 3. alla prossima apertura: la richiesta. Una finestra sola, sopra tutto, che si legge intera su tutti i telefoni; all'iPhone non si chiede ancora niente
        await riapre(B); atteso(await compare(B), 'alla prima apertura l\'app chiede se si vogliono gli avvisi')
        for nome, m in list(TELEFONI.items()) + [('stretto', (320, 568, 20, 0))]:
            await schermo(B, *m); await B.wait_for_timeout(150); f = await foglio(B, m[2], m[3])
            atteso(f and f['t'] == 'chiedi' and f['dentro'] and f['intero'] and f['modale'] and f['sopra'] and f['pagina'] and all(h >= 44 and w >= 200 for _, _, w, h in f['tasti']), f'{nome}: la finestra sta nello schermo, intera, coi tasti da dito: {f}')
        await schermo(B, *TELEFONI['telefono b'])
        atteso([t[:2] for t in f['tasti']] == [['Attiva', 'si'], ['No, grazie', 'no']] and all(x in f['testo'] for x in ('chi scrive', 'non il messaggio', 'la frase scelta', 'numero rosso', 'app chiusa', 'Se dici di no, puoi attivarlo quando vuoi', 'Impostazioni')), f'dice che cosa arriva e che cosa si legge, prima di chiedere: {f}')
        atteso(await B.evaluate(PERMESSO) == [0, 0, 0, 0] and len(await B.query_selector_all('.fm-camp')) == 1, 'finché non si tocca «Attiva» all\'iPhone non si chiede niente')
        for tema in ('light', 'dark'):
            await B.emulate_media(color_scheme=tema); await B.wait_for_timeout(150); n, male = await leggibile(B, radici=('.fm-camp',)); atteso(n >= 4 and not male, f'{tema}: le scritte della finestra si leggono ({n}): {male}')
        await B.emulate_media(color_scheme='light'); atteso(await tira(B) and (await foglio(B))['t'] == 'chiedi', 'tirare giù col dito sopra la finestra non aggiorna la pagina sotto, e non la chiude')
        # chi non vuole movimento la vede comparire senza zoom
        await B.emulate_media(reduced_motion='reduce'); atteso(await B.evaluate("() => { const s = getComputedStyle(document.querySelector('.fm-camp [role=dialog]')); return parseFloat(s.transitionDuration) < .01 && (s.transform === 'none' || s.transform === 'matrix(1, 0, 0, 1, 0, 0)'); }"), 'con il movimento ridotto niente zoom'); await B.emulate_media(reduced_motion='no-preference')

        # 4. chi stava per toccare altro non risponde per sbaglio: per mezzo secondo la finestra non ascolta i tocchi
        await C.add_init_script("new MutationObserver(() => { const q = document.querySelector('.fm-camp [data-camp=no]'); if (q && !window._subito) { window._subito = 1; q.click(); document.querySelector('.fm-camp').click(); } }).observe(document, { childList: true, subtree: true });")
        await riapre(C); atteso(await compare(C) and await C.evaluate("() => window._subito === 1 && !localStorage['fm-c-noCampana']") and (await foglio(C))['t'] == 'chiedi', 'un tocco arrivato nell\'istante in cui compare non vale come risposta')

        # 5. chiusa senza rispondere (un tocco fuori): per oggi basta, e non è un no. Torna il giorno dopo
        atteso(await fuori(B) and not await B.evaluate("() => localStorage['fm-b-noCampana']"), 'un tocco fuori la chiude, e non è un no')
        await B.evaluate("() => FM.sync()"); atteso(await niente(B, 900), 'nella stessa visita non torna'); await B.evaluate(TORNA); atteso(await niente(B, 900), 'né tornando nell\'app lo stesso giorno'); await riapre(B); atteso(await niente(B, 900), 'né riaprendola lo stesso giorno')
        await chat(B); atteso(await B.evaluate("() => !!document.querySelector('.ch-inv [data-a=pallino]')"), 'nei Messaggi resta la riga per attivarlo'); await altrove(B)
        await domani(B, 'b'); await B.evaluate(TORNA); atteso(await compare(B), 'il giorno dopo la richiesta torna')
        # chi esce dall'app con la finestra aperta al ritorno non la ritrova: per oggi basta, e non è un no
        await B.evaluate(ESCE); atteso(await chiusa(B) and not await B.evaluate("() => localStorage['fm-b-noCampana']"), 'uscendo dall\'app la finestra va via, e non è un no'); await B.evaluate(RIENTRA); atteso(await niente(B, 900), 'al ritorno non c\'è più, per oggi')
        await domani(B, 'b'); await assente(B); atteso(await compare(B), 'e il giorno dopo torna')

        # 6. non interrompe: mentre si scrive, col menu aperto, durante la festa, con l'app bloccata o durante la configurazione aspetta; appena si è liberi compare
        async def occupata(cosa, come, libera):
            atteso(await fuori(B), f'{cosa}: chiusa'); await domani(B, 'b'); await come(); await B.evaluate(TORNA); atteso(await niente(B, 1400), f'{cosa}: la finestra aspetta'); await libera(); atteso(await compare(B, 4000), f'{cosa}: finito, compare')
        async def scrivi(): await chat(B); await B.fill('#fmTxt', 'sto scrivendo'); await B.focus('#fmTxt')
        await occupata('mentre si scrive', scrivi, lambda: B.evaluate("() => document.activeElement.blur()")); atteso(await B.input_value('#fmTxt') == 'sto scrivendo', 'quello che si stava scrivendo resta')
        await occupata('col menu aperto', lambda: B.evaluate("() => apriMenu()"), lambda: B.evaluate("() => chiudiMenu()"))
        await occupata('durante la festa', lambda: B.evaluate("() => { const d = document.createElement('div'); d.className = 'fm-festa'; d.id = 'finta'; document.body.appendChild(d); }"), lambda: B.evaluate("() => document.getElementById('finta').remove()"))
        await occupata('con la festa del giorno ancora da vedere', lambda: B.evaluate("() => { window._festa = [FM_FESTA.oggi, FM_FESTA.mostra]; FM_FESTA.oggi = () => ({ k: 'di-prova' }); FM_FESTA.mostra = () => {}; }"), lambda: B.evaluate("() => { [FM_FESTA.oggi, FM_FESTA.mostra] = window._festa; }"))
        await occupata('con l\'app bloccata', lambda: B.evaluate("() => document.documentElement.classList.add('locked')"), lambda: B.evaluate("() => document.documentElement.classList.remove('locked')"))
        async def aspetto(): await B.evaluate("apri('imp')"); await B.wait_for_timeout(250); await B.click('[data-a=aspetto]'); await B.wait_for_timeout(250)
        await occupata('durante la configurazione', aspetto, lambda: B.click('#main [data-a=ok]'))
        # chi resta occupato a lungo non se la vede comparire più tardi, a metà d'altro: se ne riparla alla prossima apertura
        await E.add_init_script("new MutationObserver((_, o) => { if (!document.documentElement) return; o.disconnect(); if (localStorage._blocca) document.documentElement.classList.add('locked'); }).observe(document, { childList: true });"); await E.evaluate("() => { localStorage._blocca = 1; }"); await riapre(E)
        atteso(await niente(E, 600), 'bloccata: la finestra aspetta'); await E.evaluate("() => { const ora = Date.now; Date.now = () => ora() + 16000; }"); await E.wait_for_timeout(700); await E.evaluate("() => { delete localStorage._blocca; document.documentElement.classList.remove('locked'); }")
        atteso(await niente(E, 1300), 'rimasta bloccata più di un quarto di minuto: la finestra non compare in ritardo'); await E.evaluate(TORNA); atteso(await compare(E), 'alla visita dopo sì')

        # 7. «Attiva»: il permesso si chiede dentro il tocco, il telefono è iscritto, la finestra lo dice e si chiude con «Va bene»
        await B.evaluate(SUBITO, ['attivo', 'ok']); await B.click('.fm-camp [data-camp=si]'); atteso(await finche(B, "() => FM.campanello.acceso() && (document.querySelector('.fm-camp') || {}).dataset?.t === 'attivo'", None, 6000), f'attivato dalla finestra: {await foglio(B)}')
        atteso(await B.evaluate("() => window._subito") == 1 and await compare(B) and (await foglio(B))['t'] == 'attivo', 'chi tocca due volte «Attiva» non si chiude da solo la conferma')
        f = await foglio(B); atteso(await B.evaluate(PERMESSO) == [1, 1, 1, 0] and [t[:2] for t in f['tasti']] == [['Va bene', 'ok']] and 'Avvisi attivi' in f['titolo'] and 'Impostazioni' in f['testo'] and f['dentro'] and f['intero'], f'chiesto una volta, dentro il tocco; poi dice che è attivo e dove si spegne: {await B.evaluate(PERMESSO)} {f}')
        await B.click('.fm-camp [data-camp=ok]'); atteso(await chiusa(B), '«Va bene» la chiude'); await allinea(B, R); await altrove(B); await suonate(); await manda(R, 'Chi porta il pane?'); await R.wait_for_timeout(400); atteso(len((await suonate(B))[0]) == 1, 'e il telefono suona')
        await riapre(B); atteso(await niente(B, 900), 'chi l\'ha attivato non vede più niente'); await domani(B, 'b'); await B.evaluate(TORNA); atteso(await niente(B, 900) and await B.evaluate(PERMESSO) == [0, 0, 0, 0], 'nemmeno nei giorni dopo, e non viene iscritto di nuovo')
        t = await B.evaluate("() => { apri('imp'); return new Promise(r => setTimeout(() => r((" + SCHEDA + ")()), 300)); }"); atteso(t and t[0].startswith("🔔 Avvisi e numero sull'icona Attivi") and t[2] == 'Spegni gli avvisi', f'nelle Impostazioni risulta attivo, e lì si spegne: {t}')

        # 8. «No, grazie»: non si chiede più, nemmeno nei giorni dopo; dalle Impostazioni si può sempre. Chi ha negato il permesso all'iPhone non vede niente
        await C.click('.fm-camp [data-camp=no]'); atteso(await chiusa(C) and await C.evaluate("() => JSON.parse(localStorage['fm-c-noCampana']) === 1") and await C.evaluate(PERMESSO) == [0, 0, 0, 0], '«No, grazie» la chiude senza chiedere niente all\'iPhone')
        await riapre(C); atteso(await niente(C, 900), 'chi ha detto di no non la rivede'); await domani(C, 'c'); await C.evaluate(TORNA); atteso(await niente(C, 900), 'nemmeno nei giorni dopo')
        await chat(C); atteso(await C.evaluate("() => !document.querySelector('.ch-inv')"), 'e nei Messaggi non c\'è più la riga'); t = await C.evaluate("() => { apri('imp'); return new Promise(r => setTimeout(() => r((" + SCHEDA + ")()), 300)); }"); atteso(t and t[1] == 'Attiva gli avvisi', f'dalle Impostazioni si può ancora: {t}')

        # 9. Marco scollega mentre la finestra è aperta: si toglie da sola. Ricollegato, se ne riparla alla prossima apertura
        await R.evaluate("() => FM.campanello.scollega()"); await allinea(R, E); atteso(await chiusa(E), 'scollegato da Regia: la finestra va via da sola'); await R.evaluate("u => FM.campanello.collega(u)", CAMPANA); await allinea(R, E); atteso(await niente(E, 900), 'ricollegato a metà visita: niente')
        # «Attiva», ma poi all'iPhone si risponde di no, e con calma: lo dice, con dove si cambia idea, e non chiede più
        await E.evaluate("() => { localStorage._rispondi = 'denied'; localStorage._appeso = 'permesso'; }"); await domani(E, 'e'); await E.evaluate(TORNA); atteso(await compare(E), 'alla visita dopo la richiesta c\'è'); await E.evaluate(SUBITO, ['errore', 'chiudi']); await E.click('.fm-camp [data-camp=si]')
        await E.wait_for_timeout(900); await E.evaluate("() => { delete localStorage._appeso; window._sblocca(); }") # quasi un secondo dopo il primo tocco: il mezzo secondo senza tocchi riparte da quando la finestra cambia
        atteso(await finche(E, "() => (document.querySelector('.fm-camp') || {}).dataset?.t === 'errore'", None, 5000) and await E.evaluate("() => window._subito") == 1 and await compare(E), f'permesso negato: lo dice, e un tocco proprio mentre compare non lo fa sparire: {await foglio(E)}'); f = await foglio(E)
        atteso(all(x in f['testo'].lower() for x in ('permesso non concesso', 'non lo chiede più', 'impostazioni dell\'iphone', 'consenti notifiche')) and not any(x in f['testo'] for x in ('⚠️', 'riprovare')) and [t[:2] for t in f['tasti']] == [['Chiudi', 'chiudi']] and f['dentro'] and f['intero'] and await E.evaluate("() => !!document.querySelector('.fm-camp [role=alert]')"), f'dice che cosa è successo e dove si cambia idea: {f}')
        await E.click('.fm-camp [data-camp=chiudi]'); atteso(await chiusa(E) and await E.evaluate(PERMESSO) == [1, 1, 0, 0], 'chiesto una volta sola'); await domani(E, 'e'); await riapre(E); atteso(await niente(E, 900) and await E.evaluate(PERMESSO) == [0, 0, 0, 0], 'chi ha negato il permesso non viene più disturbato')
        print('errori', eR, eB, eC, eE); await b.close()
asyncio.run(main())
