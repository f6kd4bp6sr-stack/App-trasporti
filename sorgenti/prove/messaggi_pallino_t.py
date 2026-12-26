import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
"""Messaggi senza avvisi, col pallino rosso sull'icona (26/12/2026).
Family non manda notifiche: mai, nemmeno col permesso dato. Chi vuole può avere sull'icona il numero delle novità (messaggi da leggere, cene a cui
rispondere; per Marco messaggi e richieste): si attiva dalle Impostazioni, e l'iPhone chiede il permesso per le notifiche perché senza non lascia
mettere il numero. Il numero segue quello che c'è da leggere mentre l'app è aperta e resta sull'icona quando la si mette via; ad app chiusa non
cambia da solo (non c'è nessun servizio che avvisi il telefono), e le Impostazioni lo dicono.
Il telefono è finto: qui si guarda che cosa l'app chiede al sistema (numero sull'icona, permesso), non l'icona vera."""
# un iPhone con l'app sulla Home: il numero sull'icona si può mettere, il permesso è da chiedere; si segna tutto quello che l'app chiede al sistema
FINTO = """risposta => { window._pal = []; window._chiesto = 0; window._notifiche = 0; let stato = 'default';
  Object.defineProperty(navigator, 'setAppBadge', { configurable: true, value: n => { window._pal.push(n); return Promise.resolve(); } });
  Object.defineProperty(navigator, 'clearAppBadge', { configurable: true, value: () => { window._pal.push(0); return Promise.resolve(); } });
  const N = function () { window._notifiche++; }; Object.defineProperty(N, 'permission', { get: () => stato }); N.requestPermission = async () => { window._chiesto++; stato = risposta; return stato; }; window.Notification = N;
  if (navigator.serviceWorker && navigator.serviceWorker.getRegistration) navigator.serviceWorker.getRegistration().then(r => { if (r) r.showNotification = () => { window._notifiche++; return Promise.resolve(); }; }).catch(() => {}); }"""
ULTIMO = "() => window._pal.length ? window._pal[window._pal.length - 1] : null"
SCHEDA = "() => { const c = [...document.querySelectorAll('.card')].find(x => /Pallino sull'icona/.test((x.querySelector('h3') || {}).innerText || '')); return c ? [c.innerText.replace(/\\s+/g, ' ').trim(), !!c.querySelector('[data-a=pallino]')] : null; }"
VIA = "v => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => v }); document.dispatchEvent(new Event('visibilitychange')); }"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        await B.evaluate(FINTO, 'granted'); await C.evaluate(FINTO, 'denied'); await R.evaluate(FINTO, 'granted')

        # 1. senza permesso l'app non tocca l'icona e non chiede niente da sola, nemmeno con messaggi da leggere
        await altrove(B); await manda(R, 'Stasera pizza?', 'Alle otto'); await allinea(B); await B.wait_for_timeout(300)
        atteso(await B.evaluate("() => FM.nonLetti()") == 2 and await B.evaluate("() => [window._pal.length, window._chiesto]") == [0, 0], f"senza permesso: niente numero sull'icona e nessuna domanda: {await B.evaluate('() => [window._pal, window._chiesto]')}")

        # 2. Impostazioni → «Pallino sull'icona»: dice che cos'è e che cosa non è, prima di chiedere il permesso
        await B.evaluate("apri('imp')"); await B.wait_for_timeout(400); t, tasto = await B.evaluate(SCHEDA)
        atteso(tasto and 'non manda notifiche' in t and 'non cambia da solo' in t, f'prima di attivarlo si legge che non arrivano notifiche e che ad app chiusa il numero non cambia: {t}')
        await B.click('[data-a=pallino]'); await B.wait_for_timeout(400); t, tasto = await B.evaluate(SCHEDA)
        atteso(await B.evaluate("() => window._chiesto") == 1 and not tasto and t.startswith("🔴 Pallino sull'icona Attivo") and 'non cambia da solo' in t and 'non arrivano notifiche' in t, f'attivato con un tocco, e lo dice ancora: {t}')
        atteso(await B.evaluate(ULTIMO) == 2, f"attivato: sull'icona c'è subito il numero dei messaggi da leggere: {await B.evaluate('() => window._pal')}")

        # 3. il numero segue quello che c'è da leggere: arriva un messaggio, sale; messa via l'app resta; letti i messaggi, sparisce
        await manda(R, 'Chi viene?'); await allinea(B); await B.wait_for_timeout(300); atteso(await B.evaluate(ULTIMO) == 3, f"arriva un messaggio con l'app aperta: il numero sale: {await B.evaluate(ULTIMO)}")
        await B.evaluate(VIA, True); await B.wait_for_timeout(200); atteso(await B.evaluate(ULTIMO) == 3, f"messa via l'app, sull'icona resta il numero: {await B.evaluate(ULTIMO)}")
        await B.evaluate(VIA, False); await chat(B); await B.wait_for_timeout(900); atteso(await B.evaluate("() => FM.nonLetti()") == 0 and await B.evaluate(ULTIMO) == 0, f"letti i messaggi, il numero sparisce dall'icona: {await B.evaluate(ULTIMO)}")
        await B.evaluate(VIA, True); await B.wait_for_timeout(200); atteso(await B.evaluate(ULTIMO) == 0, "e messa via l'app l'icona resta pulita"); await B.evaluate(VIA, False)

        # 4. permesso negato: lo dice, e l'icona non si tocca
        await altrove(C); await C.evaluate("apri('imp')"); await C.wait_for_timeout(400); await C.click('[data-a=pallino]'); await C.wait_for_timeout(400)
        atteso('permesso non concesso' in await C.inner_text('#main, main, body') and await C.evaluate("() => window._pal.length") == 0 and (await C.evaluate(SCHEDA))[1], 'permesso negato: lo dice, il tasto resta e non si mette nessun numero')

        # 5. l'app di Marco: stessa scheda nelle Impostazioni; il numero conta i messaggi da leggere
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=imp]'); await R.wait_for_timeout(400); t, tasto = await R.evaluate(SCHEDA)
        atteso(tasto and 'non manda notifiche' in t and 'non cambia da solo' in t, f'Marco: prima di attivarlo si legge che cosa non fa: {t}')
        await R.click('#fmCorpo [data-a=pallino]'); await R.wait_for_timeout(400); t, tasto = await R.evaluate(SCHEDA); atteso(not tasto and 'non cambia da solo' in t and 'non arrivano notifiche' in t, f'Marco: attivato, e lo dice ancora: {t}')
        await manda(B, 'Vengo io'); await allinea(R); await R.wait_for_timeout(300); atteso(await R.evaluate(ULTIMO) == 1, f"Marco: un messaggio da leggere, un numero sull'icona: {await R.evaluate('() => window._pal')}")

        # 6. nessun avviso: in tutto questo l'app non ha mai mostrato una notifica, nemmeno col permesso dato
        n = [await P.evaluate("() => window._notifiche") for P in (B, C, R)]; atteso(n == [0, 0, 0], f'nessuna notifica mostrata: {n}')
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
