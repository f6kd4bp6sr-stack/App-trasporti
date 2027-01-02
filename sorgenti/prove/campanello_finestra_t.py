"""Campanello · la finestra che si propone all'apertura non dà fastidio e non resta mai bloccata (1/1/2027). Compare solo nei primi secondi di una visita, e una visita comincia quando si
apre l'app o ci si torna dopo più di cinque minuti; un tocco dato a quello che c'era prima non vale come risposta e non passa alla pagina sotto; mentre è aperta l'app non si aggiorna da
sola; se l'iPhone o Apple non rispondono più, dopo un po' si libera. (Che cosa dice e a chi chiede: campanello_da_se_t e campanello_da_se_gia_t.)"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
exec(open(os.path.join(QUI, 'leggibile.py'), encoding='utf-8').read())
# le attese lunghe (Apple, l'iPhone) durano venti volte meno
# «si può aggiornare?» dell'app di Marco, presa dalla pagina com'è (da sola si aggiorna solo su https, e qui non c'è)
async def libero(P): return await P.evaluate('(()=>{const a=' + (await P.evaluate("async () => (await fetch('index.html')).text()")).split('const libero=()=>{const a=')[1].split('\n')[0].rstrip(';') + ')()')
SVELTO = "() => { const st = window.setTimeout; window.setTimeout = (f, ms, ...a) => st(f, ms >= 5000 ? ms / 20 : ms, ...a); }"
TIPO = "t => (document.querySelector('.fm-camp') || { dataset: {} }).dataset.t === t"
CHIAVE = "k => { const x = Object.keys(localStorage).find(y => y.endsWith('-' + k)); return x ? JSON.parse(localStorage[x]) : null; }"
ISCRITTO = "() => Object.values(FM.mio().push || {}).some(x => x.e)"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); T = {}
        for k in 'bcd': T[k] = await persona(b, R, k)
        (B, eB), (C, eC), (D, eD) = (T[k] for k in 'bcd'); await allinea(R, B, C, D, R)
        for P in (R, B, C, D): await pronto(P)
        await collega(b, R); await allinea(B, C, D)
        for P in (B, C, D): await schermo(P, 390, 844, 47, 34)
        async def riapre(P): await riaperta(P); await P.evaluate(TOGLI)

        # 1. solo nei primi secondi di una visita. Con la rete lenta il primo controllo riuscito può arrivare quando si sta già facendo altro: allora non compare, e se ne riparla la volta dopo
        await C.route('https://api.github.com/**', lambda r: r.abort()); await C.reload(); await C.wait_for_timeout(900); await C.evaluate(TOGLI); await C.evaluate("() => { const ora = Date.now; Date.now = () => ora() + 16000; }")
        await C.unroute('https://api.github.com/**'); await C.evaluate("() => FM.sync()"); atteso(await C.evaluate("() => FM.stato.fase") == 'ok' and await niente(C), 'primo controllo riuscito dopo un quarto di minuto: la finestra non compare')
        # un messaggio che arriva con l'app aperta, o un'uscita di un attimo, non fanno ricominciare la visita
        await C.evaluate("() => { navigator.serviceWorker.dispatchEvent(new MessageEvent('message', { data: 'campana' })); return FM.sync(); }"); atteso(await niente(C), 'un avviso arrivato con l\'app aperta non fa comparire la finestra')
        await C.evaluate(ESCE); await C.evaluate(RIENTRA); atteso(await niente(C), 'chi esce un attimo e torna è ancora nella stessa visita'); await assente(C); atteso(await compare(C), 'tornando dopo più di cinque minuti, sì')

        # 2. i tocchi. Il telefono è lento e la finestra non si è ancora vista: un tocco arrivato lì non vale, anche se è passato quasi un secondo; e non vale un tocco dato prima e consegnato dopo
        await B.add_init_script("new MutationObserver(() => { const q = document.querySelector('.fm-camp [data-camp=no]'); if (!q || window._prima) return; window._prima = new MouseEvent('click', { bubbles: true }); const t = performance.now(); while (performance.now() - t < 900); q.click(); }).observe(document, { childList: true, subtree: true });")
        await riapre(B); atteso(await compare(B) and await B.evaluate(CHIAVE, 'noCampana') is None, 'un tocco arrivato prima che la finestra si vedesse non vale come risposta')
        await B.evaluate("() => { document.querySelector('.fm-camp [data-camp=no]').dispatchEvent(_prima); }"); atteso(await B.evaluate(CHIAVE, 'noCampana') is None and await B.evaluate(TIPO, 'chiedi'), 'né un tocco dato prima e arrivato dopo')
        # un telefono che segnasse male l'ora dei tocchi non resta con la finestra bloccata davanti: dopo due secondi e mezzo ogni tocco vale
        MALE = "() => { const e = new MouseEvent('click', { bubbles: true }); Object.defineProperty(e, 'timeStamp', { value: 0 }); document.querySelector('.fm-camp').dispatchEvent(e); }"
        await B.evaluate(MALE); atteso(await finche(B, "() => performance.now() - document.querySelector('.fm-camp.su').dataset.da > 2600", None, 4000), 'aperta'); await B.evaluate(MALE); atteso(await chiusa(B) and await B.evaluate(CHIAVE, 'noCampana') is None, 'la finestra non resta mai bloccata')
        await domani(B, 'b'); await assente(B); atteso(await compare(B), 'il giorno dopo torna')
        # il secondo tocco di un doppio tocco non passa alla pagina sotto: la finestra chiusa per un attimo lo ferma
        q = await B.locator('.fm-camp [data-camp=no]').bounding_box(); x, y = q['x'] + q['width'] / 2, q['y'] + q['height'] / 2
        await B.evaluate("([x, y]) => addEventListener('click', () => setTimeout(() => { const e = document.elementFromPoint(x, y); window._la = !!e && !!e.closest('.fm-camp'); }, 320), { once: true, capture: true })", [x, y])
        await B.mouse.click(x, y); atteso(await chiusa(B) and await B.evaluate("() => window._la") is True and await B.evaluate(CHIAVE, 'noCampana') == 1, 'un tocco vero risponde; quello subito dopo, nello stesso punto, non arriva alla pagina sotto')

        # 3. il dito: con la finestra la pagina sotto sta ferma e non si aggiorna; senza, lo stesso gesto aggiorna (è la controprova)
        await C.evaluate("() => { window._mossi = []; document.addEventListener('touchmove', e => setTimeout(() => _mossi.push(e.defaultPrevented)), true); }"); atteso(await tira(C) and await C.evaluate("() => _mossi.length > 3 && _mossi.every(Boolean)"), f'finestra aperta: il dito sul velo non muove niente: {await C.evaluate("() => _mossi")}')
        # mentre è aperta l'app non si aggiorna da sola: la ricarica la farebbe sparire prima che si sia risposto
        await C.route('**/family/c/version.json*', lambda r: r.fulfill(json={'v': 'zzzz'})); await C.evaluate("() => { window._viva = 1; return controlla(); }"); await C.wait_for_timeout(700)
        atteso(await C.evaluate("() => window._viva === 1") and await C.evaluate(TIPO, 'chiedi'), 'versione nuova con la finestra aperta: l\'app non si ricarica')
        atteso(await fuori(C), 'chiusa')
        async with C.expect_navigation(): await C.evaluate("() => { controlla(); }")
        await C.unroute('**/family/c/version.json*'); atteso(await finche(C, "() => window.FM && FM.stato.fase === 'ok'", None, 12000) and await C.evaluate("() => window._viva === undefined"), 'chiusa la finestra, si aggiorna')
        await C.evaluate(TOGLI); atteso(not await tira(C), 'senza finestra lo stesso gesto aggiorna la pagina (la controprova)')

        # 4. la tastiera (iPad): il giro del Tab resta nella finestra, Esc la chiude come un tocco fuori, e si torna dov'era il cursore
        await C.evaluate(TOGLI); await domani(C, 'c'); await C.evaluate("() => document.getElementById('menuBtn').focus()"); await assente(C); atteso(await compare(C), 'il giorno dopo torna'); giro = []
        for t in ('Tab', 'Tab', 'Tab', 'Shift+Tab', 'Shift+Tab', 'Shift+Tab', 'Shift+Tab'): await C.keyboard.press(t); giro.append(await C.evaluate("() => { const a = document.activeElement; return a && a.closest('.fm-camp') ? a.dataset.camp || 'finestra' : 'fuori'; }"))
        atteso(giro == ['si', 'no', 'si', 'no', 'si', 'no', 'si'], f'il Tab gira tra i due tasti: {giro}'); await C.keyboard.press('Escape')
        atteso(await chiusa(C) and await C.evaluate(CHIAVE, 'noCampana') is None and await C.evaluate("() => (document.activeElement || {}).id") == 'menuBtn', 'Esc la chiude, e non è un no; il cursore torna dov\'era')

        # 5. testo «molto grande»: la finestra sta nello schermo, e se non ci sta tutta scorre fino all'ultimo tasto, che si tocca. Nel tema scuro è scura
        await domani(C, 'c'); await C.evaluate("() => { document.body.style.zoom = 1.25; }"); await assente(C); atteso(await compare(C), 'col testo molto grande compare')
        for nome, (w, h, su, giu) in {**TELEFONI, 'stretto': (320, 568, 20, 0)}.items():
            await schermo(C, w, h, su, giu); await C.wait_for_timeout(150)
            v = await C.evaluate("""([su, giu]) => { const d = document.querySelector('.fm-camp [role=dialog]'), r = d.getBoundingClientRect(), b = d.querySelector('[data-camp=no]'); d.scrollTop = 1e6; const q = b.getBoundingClientRect(), p = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2); d.scrollTop = 0;
              return { dentro: r.top >= su - 1 && r.bottom <= innerHeight - giu + 1 && r.left >= 0 && r.right <= innerWidth, ultimo: p === b, alto: q.height, largo: document.documentElement.scrollWidth <= innerWidth }; }""", [su, giu]); atteso(v['dentro'] and v['ultimo'] and v['alto'] >= 44 and v['largo'], f'{nome}, testo molto grande: {v}')
        # lì, dove non ci sta tutta, il dito la fa scorrere; dove ci sta, la pagina sotto resta ferma
        DITO = "() => { const d = document.querySelector('.fm-camp [role=dialog]'), t = new Touch({ identifier: 1, target: d, clientX: 100, clientY: 200 }), e = new TouchEvent('touchmove', { bubbles: true, cancelable: true, touches: [t], targetTouches: [t], changedTouches: [t] }); d.dispatchEvent(e); return [d.scrollHeight > d.clientHeight, e.defaultPrevented]; }"; await schermo(C, 320, 400, 20, 0); await C.wait_for_timeout(150); grande = await C.evaluate(DITO)
        await C.evaluate("() => { document.body.style.zoom = ''; }"); await schermo(C, 390, 844, 47, 34); await C.wait_for_timeout(150); intera = await C.evaluate(DITO); atteso(grande == [True, False] and intera == [False, True], f'il dito sulla finestra: {grande} {intera}'); chiari = {}
        for tema in ('light', 'dark'): await C.emulate_media(color_scheme=tema); await C.wait_for_timeout(120); chiari[tema] = await C.evaluate("() => { const [r, g, b] = getComputedStyle(document.querySelector('.fm-camp [role=dialog]')).backgroundColor.match(/[\\d.]+/g).map(Number); return (r + g + b) / 3; }")
        await C.emulate_media(color_scheme='light')
        for scelto in ('scuro', 'chiaro'): # il tema scelto nell'app vale più di quello dell'iPhone
            await C.emulate_media(color_scheme='light' if scelto == 'scuro' else 'dark'); await C.evaluate("t => { document.documentElement.dataset.tema = t; }", scelto); await C.wait_for_timeout(120); chiari[scelto] = await C.evaluate("() => { const [r, g, b] = getComputedStyle(document.querySelector('.fm-camp [role=dialog]')).backgroundColor.match(/[\\d.]+/g).map(Number); return (r + g + b) / 3; }")
        await C.evaluate("() => { delete document.documentElement.dataset.tema; }"); await C.emulate_media(color_scheme='light'); atteso(chiari['light'] > 230 and chiari['dark'] < 60 and chiari['scuro'] < 60 and chiari['chiaro'] > 230, f'chiara nel tema chiaro, scura nel tema scuro: {chiari}'); atteso(await fuori(C), 'chiusa')

        # 6. Apple non risponde più: mentre aspetta il tasto lo dice e la finestra non si chiude; poi si libera, dice che cosa è successo, e una risposta arrivata dopo non cambia niente
        await D.evaluate("() => { localStorage._appeso = 'iscrizione'; }"); await riapre(D); atteso(await compare(D), 'la richiesta'); await D.evaluate(SVELTO); await D.click('.fm-camp [data-camp=si]'); await D.wait_for_timeout(150)
        atteso(await D.evaluate("() => { const t = document.querySelector('.fm-camp [data-camp=si]'); return [t.innerText, t.disabled]; }") == ['Attendo…', True], 'mentre aspetta il tasto lo dice'); await D.mouse.click(6, 300); await D.wait_for_timeout(100); atteso(await D.evaluate(TIPO, 'chiedi'), 'e un tocco fuori non la chiude')
        ok = await finche(D, TIPO, 'errore', 5000); t = (await foglio(D))['testo']; atteso(ok and 'Apple non risponde' in t and 'Puoi riprovare' in t and await compare(D), f'non resta ad aspettare per sempre: {await foglio(D)}'); await D.click('.fm-camp [data-camp=chiudi]'); atteso(await chiusa(D), 'e si chiude')
        await D.evaluate("() => { delete localStorage._appeso; _sblocca(); }"); await D.wait_for_timeout(500); atteso(not await D.evaluate("() => FM.campanello.acceso()") and not await D.evaluate(ISCRITTO), 'la risposta arrivata dopo non iscrive di nascosto')
        await D.evaluate("() => FM.attivaPallino()"); atteso(await D.evaluate("() => FM.campanello.acceso()") and await D.evaluate(ISCRITTO), 'riprovando si attiva')
        # «Spegni» mentre l'iscrizione non si lascia togliere: risulta spento lo stesso, e la finestra si chiude
        await D.evaluate("() => { localStorage['fm-d-campanaDaDire'] = 1; localStorage._appeso = 'via'; }"); await assente(D); atteso(await compare(D) and (await foglio(D))['t'] == 'attivo', 'lo dice, con «Spegni»'); await D.click('.fm-camp [data-camp=spegni]')
        atteso(await chiusa(D) and not await D.evaluate("() => FM.campanello.acceso()") and not await D.evaluate(ISCRITTO), 'spento, anche se l\'iPhone non risponde'); await D.evaluate("() => { delete localStorage._appeso; _sblocca(); }"); await D.wait_for_timeout(200)
        # l'iPhone chiede il permesso e non torna più indietro
        await D.evaluate("() => { ['fm-d-noCampana', 'fm-d-campanaVista', '_permesso'].forEach(k => localStorage.removeItem(k)); localStorage._appeso = 'permesso'; }"); await assente(D); atteso(await compare(D) and (await foglio(D))['t'] == 'chiedi', 'la richiesta'); await D.click('.fm-camp [data-camp=si]')
        atteso(await finche(D, TIPO, 'errore', 7000) and await compare(D), 'permesso senza risposta: la finestra si libera'); await D.click('.fm-camp [data-camp=chiudi]'); atteso(await chiusa(D), 'e si chiude'); await D.evaluate("() => { delete localStorage._appeso; _sblocca(); }")
        # chi aveva detto di no e poi attiva da Impostazioni ha cambiato idea: il no di prima non vale più
        await B.evaluate("() => FM.attivaPallino()"); atteso(await B.evaluate("() => FM.campanello.acceso()") and not await B.evaluate(CHIAVE, 'noCampana'), 'attivato da Impostazioni: il «No, grazie» di prima non vale più')

        # l'iPhone ha buttato l'iscrizione, e per rifarla vuole un tocco: il telefono non resta «attivo» per finta. Regia lo vede da attivare, e la finestra chiede quel tocco
        await B.evaluate("() => { ['fm-b-campanaVista'].forEach(k => localStorage.removeItem(k)); delete localStorage._push; localStorage._serveTocco = 1; }"); await B.wait_for_timeout(3100); await assente(B); atteso(await compare(B) and (await foglio(B))['t'] == 'chiedi' and not await B.evaluate("() => FM.campanello.acceso()"), f'serve un tocco per rifarla: lo chiede, {await foglio(B)}')
        await allinea(B, R); atteso((await R.evaluate("() => Object.fromEntries(FM.campanello.chi())"))['b'] == 0, 'e in Regia risulta da attivare'); await B.click('.fm-camp [data-camp=si]'); atteso(await finche(B, TIPO, 'attivo', 5000) and await B.evaluate("() => FM.campanello.acceso()"), 'col tocco riparte')
        await compare(B); await B.click('.fm-camp [data-camp=ok]'); atteso(await chiusa(B), 'chiusa'); await allinea(B, R); atteso((await R.evaluate("() => Object.fromEntries(FM.campanello.chi())"))['b'] == 1, 'e Regia lo rivede attivo')

        # 7. l'app di Marco: la simulazione della festa lasciata accesa non nasconde la richiesta per sempre (prima la festa, poi lei); col foglio delle fermate aperto aspetta
        await R.evaluate("() => { localStorage['fm-r-festa-prova'] = JSON.stringify({ on: true }); }"); await riaperta(R); atteso(await finche(R, "() => !!document.querySelector('.fm-festa')", None, 4000) and await niente(R, 300), 'simulazione accesa: prima la festa')
        # guardata con calma: anche se sono passati più di quindici secondi, finita la festa la richiesta arriva
        await R.evaluate("() => { const o = Date.now; window._ora = () => { Date.now = o; }; Date.now = () => o() + 20000; }"); await R.wait_for_timeout(1100)
        await R.evaluate("() => document.querySelector('.fm-festa').remove()"); atteso(await compare(R) and await libero(R) is False, 'poi la richiesta; e finché è aperta nemmeno l\'app di Marco si aggiorna da sola'); atteso(await fuori(R) and await libero(R) is True, 'chiusa'); await R.evaluate("() => { _ora(); localStorage.removeItem('fm-r-festa-prova'); }")
        await domani(R, 'r'); await R.evaluate("() => { const c = document.createElement('div'); c.className = 'vc-campo'; c.id = 'finto'; c.dataset.foglio = 'mezzo'; c.innerHTML = '<div class=\"vc-foglio\" style=\"position:fixed;left:0;right:0;bottom:0;height:300px;z-index:99999;background:#fff\">fermate</div>'; document.body.appendChild(c); }")
        await assente(R); atteso(await niente(R, 1400), 'foglio delle fermate aperto: aspetta'); await R.evaluate("() => { document.querySelector('#finto').dataset.foglio = 'chiuso'; }"); atteso(await compare(R, 4000), 'chiuso il foglio, compare')
        atteso(await fuori(R), 'chiusa'); await domani(R, 'r'); await R.evaluate("() => { const c = document.querySelector('#finto'); c.dataset.foglio = 'mezzo'; c.firstChild.style.zIndex = -1; }"); await assente(R); atteso(await compare(R), 'un foglio rimasto aperto in una pagina che non si vede non conta')
        # 8. l'app Carte ha lo stesso motore ma sta da sola: non propone niente
        K, eK = await ctx(b); await K.goto('http://localhost:8766/carte/'); atteso(await finche(K, "() => !!window.FM", None, 8000) and await niente(K, 1500) and await K.evaluate("() => !FM.cfg() && typeof window.FM_OCCUPATA === 'undefined'"), 'app Carte: niente finestra')
        print('errori', eR, eB, eC, eD, eK); await b.close()
asyncio.run(main())
