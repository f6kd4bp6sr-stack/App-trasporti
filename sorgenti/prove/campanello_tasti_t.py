"""Campanello · i tasti «Attiva» e «Spegni» (2/1/2027).
- un errore di prima non resta scritto sotto «Attivi»: quando il telefono si iscrive da solo, sparisce;
- due tocchi di fila fanno quello che si voleva, non il contrario, che Apple risponda subito o tardi;
- il riquadro «Avvisi» di Marco, in Oggi, porta alla scheda delle Impostazioni: lì si legge che cosa arriva, si attiva, si vede che si aspetta e com'è andata;
- dopo un «No, grazie» chi tocca «Attiva» ha cambiato idea, anche se Apple non risponde: la riga nei Messaggi torna, e alla visita dopo il telefono si iscrive da solo."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
CARTA = "() => { const c = [...document.querySelectorAll('.card')].find(x => x.offsetParent && /Avvisi e numero sull'icona/.test((x.querySelector('h3') || {}).innerText || '')); return c ? c.innerText.replace(/\\s+/g, ' ') : ''; }"
VAI = {'b': "() => { apri('casa'); apri('imp'); }", 'r': "() => { document.querySelector('#fmMenuBtn').click(); [...document.querySelectorAll('#fmMenuV button')].find(x => /Impostazioni/.test(x.innerText)).click(); }"}
ATTIVA, SPEGNI = '.card [data-a=pallino]', '.card [data-a=campanavia]'
OGGI = "() => { document.querySelector('#fmTab [data-t=calendario]').click(); document.querySelector('#fmTab [data-t=oggi]').click(); }"
ACCESO = "a => FM.campanello.acceso() === a"
SVELTO = "() => { if (window._svelto) return; window._svelto = 1; const st = window.setTimeout; window.setTimeout = (f, ms, ...a) => st(f, ms >= 5000 ? ms / 20 : ms, ...a); }"
LENTA = "([a, v]) => { window._t = [a, v]; if (!window._len) { window._len = 1; const P = PushManager.prototype, s = P.subscribe, g = P.getSubscription, w = ms => new Promise(r => setTimeout(r, ms)); P.subscribe = async function (o) { await w(_t[0]); return s.call(this, o); }; P.getSubscription = async function () { const x = await g.call(this); if (x) { const u = x.unsubscribe; x.unsubscribe = async () => { await w(_t[1]); return u(); }; } return x; }; } }"
# la scheda (titolo e tasto) si vede davvero: non sotto la testata né sotto la barra in basso
INVISTA = "() => { const c = [...document.querySelectorAll('.card')].find(x => x.offsetParent && /Avvisi e numero sull'icona/.test((x.querySelector('h3') || {}).innerText || '')); return !!c && [c.querySelector('h3'), c.querySelector('button')].every(e => { const r = e.getBoundingClientRect(), s = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!s && (s === e || e.contains(s)); }); }"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); await allinea(R, B, R); await schermo(B, 390, 844, 47, 34); await schermo(R, 402, 874, 62, 34)
        for P in (R, B): await pronto(P); await altrove(P)
        await collega(b, R); await allinea(B)
        for P in (R, B):
            if await compare(P, 2500): await fuori(P)
            await P.evaluate("() => { window._al = []; window.alert = t => { _al.push(t); }; }")

        # 1. Apple non risponde: si legge nella scheda. Alla visita dopo il telefono si iscrive da solo, e quell'errore non c'è più
        for chi, P in (('b', B), ('r', R)):
            await P.evaluate("() => { localStorage._noApple = 1; }"); await P.evaluate(VAI[chi]); await P.wait_for_timeout(300); await P.tap(ATTIVA); await finche(P, "() => document.body.innerText.includes('Apple non risponde')"); t = await P.evaluate(CARTA); atteso('⚠️' in t and 'Apple non risponde' in t and 'Attivi anche' not in t, f'{chi}: Apple non risponde, e si legge: {t}')
            await P.evaluate("() => { delete localStorage._noApple; }"); await altrove(P); await assente(P); atteso(await compare(P, 9000) and (await foglio(P))['t'] == 'attivo', f'{chi}: alla visita dopo si iscrive da solo'); await P.tap('.fm-camp [data-camp=ok]'); await chiusa(P); await P.evaluate(VAI[chi]); await P.wait_for_timeout(300); t = await P.evaluate(CARTA)
            atteso('Attivi anche ad app chiusa' in t and '⚠️' not in t, f'{chi}: attivi, e l\'errore di prima non c\'è più: {t}')

        # 2. due tocchi veri di fila: «Spegni» spegne e «Attiva» attiva, anche quando il tasto ha già cambiato faccia sotto il dito
        for chi, P, casi in (('b', B, ((0, 0, 130), (0, 0, 250), (0, 0, 400), (300, 50, 130), (300, 50, 400), (800, 200, 250), (700, 600, 0))), ('r', R, ((0, 0, 130), (300, 50, 250), (700, 600, 0)))):
            for iscr, via, ms in casi:
                await P.evaluate(LENTA, [iscr, via])
                quando = f'a {ms} ms' if ms else 'e un attimo dopo la risposta'
                for sel, vuole in ((SPEGNI, False), (ATTIVA, True)):
                    await P.evaluate("s => document.querySelector(s).scrollIntoView({ block: 'center' })", sel); await P.wait_for_timeout(600); q = await P.locator(sel).first.bounding_box(); x, y = q['x'] + q['width'] / 2, q['y'] + q['height'] / 2
                    await P.touchscreen.tap(x, y)
                    if not ms: await finche(P, '([s, a]) => { const b = document.querySelector(s); return FM.campanello.acceso() === a && !!b && !b.disabled; }', [ATTIVA if sel == SPEGNI else SPEGNI, vuole]) # 0: chi tocca di nuovo un attimo dopo che Apple, lenta, ha risposto
                    await P.wait_for_timeout(ms or 120); await P.touchscreen.tap(x, y); await P.wait_for_timeout(ms + 500 + 2 * (iscr + via)); ora = await P.evaluate("() => FM.campanello.acceso()")
                    atteso(ora == vuole, f'{chi}: due tocchi su «{"Attiva" if vuole else "Spegni"}» {quando}, Apple in {iscr} e {via} ms: {"acceso" if ora else "spento"}')
                    if ora != vuole: await P.evaluate("v => v ? FM.attivaPallino() : FM.campanello.spegni()", vuole); await P.evaluate(VAI[chi])

        # 3. Marco aveva detto «No, grazie». Il riquadro in Oggi apre la scheda, senza chiedere ancora niente; da lì tocca «Attiva», e Apple tace
        await R.evaluate("async () => { _t = [0, 0]; await FM.campanello.spegni(); delete localStorage._permesso; _push.chieste = 0; localStorage._appeso = 'iscrizione'; }"); await R.evaluate(OGGI); await R.wait_for_timeout(300); await R.evaluate("() => document.querySelector('[data-go=pallino]').scrollIntoView({ block: 'center' })"); await R.wait_for_timeout(300); atteso('Avvisi' in await R.inner_text('[data-go=pallino]') and await R.evaluate("() => localStorage['fm-r-noCampana']") == '1', 'il riquadro c\'è, e aveva detto di no')
        await R.tap('[data-go=pallino]'); await R.wait_for_timeout(700); atteso(await R.evaluate(INVISTA) and await R.evaluate("() => [_push.chieste, _al.length]") == [0, 0], f'il riquadro apre la scheda degli avvisi, già in vista, e non chiede ancora niente: {await R.evaluate(INVISTA)} {await R.evaluate("() => [_push.chieste, _al]")}')
        if await R.evaluate(CARTA) == '': await R.evaluate("() => { delete localStorage._appeso; window._sblocca && _sblocca(); }"); await R.evaluate("async () => { await FM.campanello.spegni(); delete localStorage._permesso; localStorage._appeso = 'iscrizione'; }"); await R.evaluate(VAI['r']); await R.wait_for_timeout(300)
        await R.evaluate(SVELTO); await R.tap(ATTIVA); await R.wait_for_timeout(120); t = await R.evaluate(CARTA); atteso('Attendo…' in t, f'si vede che aspetta: {t}'); atteso(await finche(R, "() => document.body.innerText.includes('Apple non risponde')", None, 5000) and '⚠️' in await R.evaluate(CARTA) and await R.evaluate("() => _al.length") == 0, f'e com\'è andata si legge lì: {await R.evaluate(CARTA)} {await R.evaluate("() => _al")}')
        # toccando «Attiva» ha cambiato idea: la riga nei Messaggi torna, e alla visita dopo, se Apple risponde, è fatta
        await chat(R); atteso(await R.evaluate("() => !!document.querySelector('.ch-inv')"), 'la riga «Attiva» nei Messaggi è tornata'); await R.evaluate("() => { delete localStorage._appeso; window._sblocca && _sblocca(); }"); await altrove(R); await assente(R); atteso(await finche(R, ACCESO, True, 6000), 'alla visita dopo si iscrive da solo'); await compare(R); await fuori(R)

        # 4. senza il campanello il riquadro è quello di prima: il permesso per il numero si chiede lì, con un tocco
        await R.evaluate("async () => { FM.campanello.scollega(); await FM.sync(); delete localStorage._permesso; _push.chieste = _push.colTocco = 0; }"); await R.evaluate(OGGI); await R.wait_for_timeout(300); await R.evaluate("() => document.querySelector('[data-go=pallino]').scrollIntoView({ block: 'center' })"); await R.wait_for_timeout(200); atteso('Pallino' in await R.inner_text('[data-go=pallino]'), 'scollegato: il riquadro «Pallino»')
        await R.tap('[data-go=pallino]'); atteso(await finche(R, "() => !document.querySelector('[data-go=pallino]')") and await R.evaluate("() => [_push.chieste, _push.colTocco, FM_TAB(), _al.length]") == [1, 1, 'oggi', 0], f'chiede il permesso e sparisce: {await R.evaluate("() => [_push.chieste, _push.colTocco, FM_TAB(), _al]")}')
        print('errori', eR, eB); await b.close()
asyncio.run(main())
