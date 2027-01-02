"""Campanello · con l'app bloccata (Face ID o codice, 2/1/2027). Avvisi veri del browser.
- toccato l'avviso l'app si apre bloccata sui Messaggi: sbloccata, quello che si ha davanti conta subito come letto, senza dover scorrere (numero, fascia, avviso, conto per la busta dopo);
- lo stesso tornandoci dopo più di cinque minuti, quando si riblocca da sola;
- lo stesso se il codice si batte mentre l'app sta ancora rileggendo lo spazio di famiglia (GitHub lento): col cursore in un campo la pagina non si rifà, e il messaggio non c'era nemmeno;
- finché è bloccata niente conta come letto, e i tasti premuti per sbloccare non contano come «sta già facendo altro»: il tocco sull'avviso porta lo stesso ai Messaggi."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
BLOCCA = "async ([k, s, sale]) => { const b64 = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\\+/g, '-').replace(/\\//g, '_').replace(/=+$/, ''); localStorage[k] = JSON.stringify({ on: true, pin: b64(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(sale + '2468'))) }); sessionStorage[s] = String(Date.now()); }"
CHIUSA = "() => document.documentElement.classList.contains('locked')"
DOVE_E = "() => typeof pagina === 'string' ? pagina : FM_TAB()"
PRONTA = "() => document.documentElement.classList.contains('locked') && FM.stato.fase === 'ok' && (typeof pagina === 'string' ? pagina : FM_TAB()) === 'messaggi' && FM.nonLetti() === 1"
API = '**/api.github.com/gists/**'
LETTO = "() => FM.nonLetti() === 0 && !document.querySelector('.fm-fascia.su') && _pal.slice(-1)[0] === 0"
TORNA_SU = "() => { delete document.visibilityState; delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); }"
VIA_DA_SEI = "() => { const ora = Date.now; Date.now = () => ora() - 6 * 60000; Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' }); try { (" + ESCE + ")(); } finally { Date.now = ora; } }"
NASCOSTE = "() => { self._cerca = self._cerca || clients.matchAll.bind(clients); clients.matchAll = async o => (await self._cerca(o)).map(c => ({ url: c.url, id: c.id, visibilityState: 'hidden', focused: false, postMessage: m => c.postMessage(m), focus: () => c.focus() })); }" # ESCE vale solo nella pagina: qui anche per il service worker
TORNATA = "async () => { delete document.visibilityState; return (" + RIENTRA + ")(); }"
async def sblocca(P):
    """con il codice di riserva, come fa chi non ha Face ID a portata di viso"""
    await P.evaluate(TOGLI)
    if await P.evaluate("() => document.getElementById('lkPinBox').hidden"): await P.click('#lkAlt')
    await P.fill('#lkPin', '2468'); await P.click('#lkPinGo'); return await finche(P, "() => !document.documentElement.classList.contains('locked')")
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium'); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await schermo(P, 402, 874, 62, 34); await altrove(P)
        await collega(b, R); await allinea(B, C); await attiva(B); await attiva(R); await allinea(R, B, C, R); T = await Telefono().prepara(B, 'family/b/'); M = await Telefono().prepara(R, 'muoviti/'); await suonate()
        for chi, X, P, altro, blocco in (('Bice', T, B, R, ['fm-lock-b', 'fm-unl-b', 'fm-pin:']), ('Marco', M, R, B, ['mv-lock', 'mv-unlocked', 'mv-pin:'])):
            await allinea(P); await chat(P); await finche(P, "() => FM.nonLetti() === 0"); await altrove(P); await P.evaluate(BLOCCA, blocco)
            # 1. app chiusa: una chiamata, un tocco sull'avviso, il codice. Non si scorre niente
            await X.chiudi(); await P.evaluate("s => sessionStorage.removeItem(s)", blocco[1]); await suonate(); await C.evaluate("() => { FM.chiamaTutti(0); return FM.sync(); }"); await C.wait_for_timeout(450); l, = await suonate(X.Q); await X.consegna(*l); n = await X.numero()
            await X.tocca(); await P.goto(X.scope); atteso(await finche(P, PRONTA, None, 9000) and n == 1, f'{chi}: aperta dall\'avviso è bloccata, sui Messaggi, e la chiamata è ancora da leggere: {await P.evaluate(DOVE_E)} {await P.evaluate("() => FM.nonLetti()")} numero {n}'); await P.wait_for_timeout(700)
            atteso(await P.evaluate("() => FM.nonLetti()") == 1, f'{chi}: bloccata, non legge nessuno'); atteso(await sblocca(P), f'{chi}: il codice sblocca'); atteso(await finche(P, LETTO, None, 2500), f'{chi}: sbloccata, la chiamata che ha davanti è letta: da leggere {await P.evaluate("() => FM.nonLetti()")}, numero {await P.evaluate("() => _pal.slice(-1)[0]")}, fascia {await P.evaluate("() => !!document.querySelector(" + chr(39) + ".fm-fascia.su" + chr(39) + ")")}')
            await P.wait_for_timeout(300); s = await X.stato(); atteso(s.get('m') == [] and not s.get('c') and await X.avvisi() == [], f'{chi}: e non c\'è più né per l\'avviso né per la busta dopo: {s.get("m")} {s.get("c")} {await X.avvisi()}')
            # 2. app viva, via da sei minuti: tornando si riblocca da sola
            await X.W.evaluate(NASCOSTE); await P.evaluate(VIA_DA_SEI); await P.wait_for_timeout(300); await allinea(C); await suonate(); await manda(C, f'Porto il pane, {chi}'); await C.wait_for_timeout(450); l, = await suonate(X.Q); await X.consegna(*l); await X.tocca(); await P.evaluate(TORNATA)
            atteso(await finche(P, PRONTA, None, 9000), f'{chi}: tornata dopo sei minuti è bloccata, sui Messaggi, con un messaggio da leggere: {await P.evaluate(CHIUSA)} {await P.evaluate(DOVE_E)} {await P.evaluate("() => FM.nonLetti()")}'); await P.wait_for_timeout(700)
            atteso(await sblocca(P) and await finche(P, LETTO, None, 2500), f'{chi}: sbloccata, il messaggio che ha davanti è letto: da leggere {await P.evaluate("() => FM.nonLetti()")}, numero {await P.evaluate("() => _pal.slice(-1)[0]")}'); await altrove(P); await allinea(P, C, altro)

        # lo spazio di famiglia arriva mentre si batte il codice
        for chi, X, P, ses in (('Bice', T, B, 'fm-unl-b'), ('Marco', M, R, 'mv-unlocked')):
            await allinea(P); await chat(P); await finche(P, "() => FM.nonLetti() === 0"); await altrove(P); await X.chiudi(); await P.evaluate("s => sessionStorage.removeItem(s)", ses); await suonate(); await manda(C, f'Col codice, {chi}'); await C.wait_for_timeout(450); l, = await suonate(X.Q); await X.consegna(*l); await X.tocca(); parti = asyncio.Event()
            async def aspetta(route): await parti.wait(); await route.fallback()
            await P.route(API, aspetta); await P.goto(X.scope); await finche(P, "() => !!document.getElementById('lkPin')"); await P.evaluate(TOGLI)
            if await P.evaluate("() => document.getElementById('lkPinBox').hidden"): await P.click('#lkAlt')
            await P.click('#lkPin'); await P.keyboard.type('24'); await P.wait_for_timeout(900); c_e = await P.evaluate("t => document.body.innerText.includes(t)", f'Col codice, {chi}'); parti.set()
            atteso(not c_e and await finche(P, PRONTA, None, 9000), f'{chi}: lo spazio si è riletto mentre si batteva il codice (altrimenti questa prova non dice niente): {c_e} {await P.evaluate("() => [document.documentElement.classList.contains(" + chr(39) + "locked" + chr(39) + "), FM.stato.fase, FM.stato.err, FM.nonLetti()]")} {await P.evaluate(DOVE_E)}'); await P.wait_for_timeout(2500); await P.keyboard.type('68'); await P.evaluate("() => document.getElementById('lkPinGo').click()") # dopo un po': ogni altro controllo è finito, e niente rifà la pagina per caso. Premuto così il cursore resta nel campo, come sull'iPhone (il mouse lo toglierebbe)
            atteso(await finche(P, LETTO, None, 2500) and await P.evaluate("t => [...document.querySelectorAll('.thread .msg')].some(m => m.innerText.includes(t))", f'Col codice, {chi}'), f'{chi}: sbloccata, il messaggio compare e conta come letto: da leggere {await P.evaluate("() => FM.nonLetti()")}, nella chat {await P.evaluate("t => [...document.querySelectorAll(" + chr(39) + ".thread .msg" + chr(39) + ")].some(m => m.innerText.includes(t))", f"Col codice, {chi}")}'); await P.unroute(API, aspetta); await altrove(P); await allinea(P, C)

        # 3. l'iPhone riporta davanti l'app prima che il tocco sull'avviso sia scritto, e il service worker non trova la pagina: intanto si preme per sbloccare. Si arriva lo stesso ai Messaggi
        await T.W.evaluate("() => { Object.defineProperty(clients, 'matchAll', { configurable: true, value: async () => [] }); }"); await B.evaluate("() => apri('casa')"); await B.evaluate(VIA_DA_SEI); await B.wait_for_timeout(400); await suonate(); await manda(C, 'E il vino?'); await C.wait_for_timeout(450); l, = await suonate(T.Q); await T.consegna(*l)
        await B.evaluate(TORNA_SU); await B.wait_for_timeout(60); atteso(await B.evaluate(CHIUSA), 'tornata, è bloccata'); await T.W.evaluate("async () => { const [n] = await registration.getNotifications(); self.dispatchEvent(new NotificationEvent('notificationclick', { notification: n })); }"); await B.wait_for_timeout(240)
        atteso(await sblocca(B) and await finche(B, "() => pagina === 'messaggi'", None, 7000), f'i tasti dello sblocco non contano come un\'altra strada presa: {await B.evaluate(DOVE_E)}')
        # un tocco dentro l'app, invece, conta come prima: chi è già altrove non viene spostato
        await finche(B, "() => FM.nonLetti() === 0"); await B.evaluate("() => apri('casa')"); await allinea(B, C); await suonate(); await manda(C, 'Ci vediamo lì'); await C.wait_for_timeout(450); l, = await suonate(T.Q); await T.consegna(*l); await T.tocca(); await B.touchscreen.tap(200, 500); ora = await B.evaluate(DOVE_E); await B.evaluate(TORNA_SU); await B.wait_for_timeout(3000); atteso(await B.evaluate(DOVE_E) == ora, f'chi ha già toccato altro resta dov\'è: {ora} → {await B.evaluate(DOVE_E)}')
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
