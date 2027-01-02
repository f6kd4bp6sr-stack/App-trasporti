"""Campanello · la pagina di Regia: che cosa fa, l'indirizzo da incollare, i passi per creare il servizio (in una tendina, col codice da copiare), la prova, chi lo riceve, scollegare.
Aprirla non cambia niente. Se qualcosa non va dice che cosa fare; un aggiornamento dei dati a metà non cancella quello che Marco sta scrivendo e non chiude i passi; sull'altro
dispositivo di Regia è già tutto collegato."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
NOTA = """(() => { window._copiati = []; window._mandati = []; window._tocco = false; addEventListener('click', () => { _tocco = true; setTimeout(() => { _tocco = false; }, 0); }, true);
  Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: async t => { if (!_tocco) throw new Error('fuori dal tocco'); _copiati.push(t); } } });
  Object.defineProperty(navigator, 'share', { configurable: true, value: async o => { if (!_tocco) throw new Error('fuori dal tocco'); _mandati.push(o); } }); })()"""
async def pagina(P, k='campanello'):
    await P.evaluate("k => { const b = document.getElementById('fmMenuBtn'); (b.offsetParent ? b : document.getElementById('mvMenuBtn')).click(); document.querySelector(`#fmMenuV [data-t=regia][data-k=${k}]`).click(); }", k); await P.wait_for_timeout(350)
async def testo(P): return ' '.join((await P.inner_text('#fmCorpo')).split())
async def scrivi(P, u): await P.fill('#cpU', u); await P.click('#fmCorpo [data-a=collega]')
DETTO = "() => (document.querySelector('#fmCorpo [role=status]') || {}).textContent || ''"
async def dice(P, pezzo, che):
    ok = await finche(P, "x => ((document.querySelector('#fmCorpo [role=status]') || {}).textContent || '').includes(x)", pezzo, 6000); atteso(ok, f'{che}: {await P.evaluate(DETTO)}')
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R); await R.evaluate(NOTA); CF['O'] = await officina(b)

        # 1. non collegato: che cosa cambia, che cosa vede il servizio, e subito il posto per l'indirizzo. Aprire la pagina non cambia niente e non chiama nessuno
        await pagina(R); t = await testo(R)
        for x in ('ad app chiusa', 'qualcuno scrive', 'invita a una cena o a una festa', 'chiama tutti', 'il nome di chi scrive', 'senza il testo', 'la frase scelta', 'Cloudflare', 'da quale sito', 'verso quali telefoni', 'non i nomi né il testo', 'workers.dev'): atteso(x in t, f'la pagina dice «{x}»: {t[:700]}')
        atteso('Hello World' not in t and await R.evaluate("() => { const q = s => document.querySelector('#fmCorpo ' + s), a = q('#cpU'), b = q('details'); return !b.open && !!(a.compareDocumentPosition(b) & 4) && q('[data-a=collega]').getBoundingClientRect().height >= 44; }"), f'prima l\'indirizzo, i passi per creare il servizio stanno chiusi sotto: {t[:600]}')
        await allinea(R); await R.wait_for_timeout(300); atteso(await R.evaluate("() => FM.mio().campanello") is None and not CF['viste'], 'aprire la pagina non salva e non chiama niente')

        # 2. i passi: si aprono con un tocco, e un aggiornamento dei dati non li richiude (Marco intanto è su Cloudflare). Il codice si copia dentro il tocco: l'iPhone non lo permette dopo
        await R.click('#fmCorpo details summary'); await R.wait_for_timeout(200); t = await testo(R)
        for x in ('account gratuito', 'Hello World', 'Deploy', 'computer'): atteso(x in t, f'i passi dicono «{x}»: {t[-900:]}')
        atteso(await R.evaluate("() => document.querySelector('#fmCorpo a[href=\"https://dash.cloudflare.com/\"]')?.rel") == 'noopener noreferrer' and not CF['viste'], 'Cloudflare si apre con un tocco')
        await R.click('#fmCorpo [data-a=copia]'); await R.wait_for_timeout(200); await R.click('#fmCorpo [data-a=manda]'); await R.wait_for_timeout(200); cop, man = await R.evaluate("() => [_copiati, _mandati]")
        atteso(cop == [SERVIZIO] and len(man) == 1 and man[0]['text'] == SERVIZIO, f'il codice copiato e mandato è quello vero: {len(cop)} {len(man)} {(cop or [""])[0][:80]}'); atteso('Copiato' in await R.inner_text('#fmCorpo [data-a=copia]'), 'lo dice il tasto')
        await R.evaluate("() => { document.querySelector('#fmCorpo details').dataset.vecchia = 1; return FM.sync(); }"); await R.wait_for_timeout(300); atteso(await R.evaluate("() => { const d = document.querySelector('#fmCorpo details'); return [!d.dataset.vecchia, d.open]; }") == [True, True] and 'Copiato' in await R.inner_text('#fmCorpo [data-a=copia]'), 'la pagina si è ridisegnata e i passi sono ancora aperti')

        # 3. indirizzi che non vanno: dice che cosa fare, non salva niente e lascia l'indirizzo scritto
        await scrivi(R, 'https://esempio.it'); await dice(R, 'workers.dev', 'un altro indirizzo'); atteso(not CF['viste'], 'un indirizzo che non è di Cloudflare non si chiama')
        await monta(CF['O'], "export default { async fetch() { return new Response('Hello World!'); } };"); await scrivi(R, CAMPANA); await dice(R, 'non con il codice di Family', 'c\'è ancora il codice d\'esempio'); await dice(R, 'chiamate gratuite', 'o le chiamate della giornata sono finite: da qui non si distinguono'); CF['giù'] = True; await scrivi(R, CAMPANA); await dice(R, 'non risponde', 'il servizio non risponde'); CF['giù'] = False
        atteso(not await R.evaluate("() => FM.campanello.collegato()") and await R.input_value('#cpU') == CAMPANA, 'finché non va non è collegato, e l\'indirizzo resta scritto')

        # 4. un aggiornamento a metà non tocca quello che si sta scrivendo; due tocchi sono uno; collegato, la pagina cambia da sola
        await R.fill('#cpU', 'campana.prova.workers.dev/'); await R.evaluate("() => document.activeElement.blur()"); await R.evaluate("() => FM.sync()"); await R.wait_for_timeout(300); atteso(await R.input_value('#cpU') == 'campana.prova.workers.dev/', 'i dati si aggiornano, l\'indirizzo resta')
        await monta(CF['O']); CF['viste'].clear(); await R.evaluate("() => { const b = document.querySelector('#fmCorpo [data-a=collega]'); b.click(); b.click(); }")
        atteso(await finche(R, "() => /Campanello collegato/.test(document.querySelector('#fmCorpo').innerText)", None, 6000) and len(CF['viste']) == 1, f'collegato con una richiesta sola: {len(CF["viste"])} {(await testo(R))[:300]}')
        t = await testo(R); atteso('campana.prova.workers.dev' in t and 'verso quali telefoni' in t and await R.query_selector('#fmCorpo details, #fmCorpo [data-a=copia]') is None, f'si vede l\'indirizzo, e i passi non servono più: {t[:500]}')

        # 5. questo telefono: prima si attiva, poi si prova; la prova suona solo qui
        atteso(await R.query_selector('#fmCorpo [data-a=prova]') is None, 'non si prova su un telefono che non ha attivato'); await R.evaluate("() => navigator.serviceWorker.register('sw.js')"); await R.click('#fmCorpo [data-a=attiva]')
        atteso(await finche(R, "() => !!document.querySelector('#fmCorpo [data-a=prova]')", None, 6000), f'attivato: compare «Prova»: {(await testo(R))[:300]}'); await suonate(); CF['viste'].clear(); await R.click('#fmCorpo [data-a=prova]'); await dice(R, 'Mandato', 'la prova'); atteso(await suonate(R) == [[{'p': 1}]] and len(CF['viste']) == 1, 'una busta sola, per questo telefono')
        await CF['O'].evaluate("() => { RISPOSTA = 410; }"); await R.click('#fmCorpo [data-a=prova]'); await dice(R, 'non è più iscritto', 'Apple non conosce più il telefono'); await CF['O'].evaluate("() => { RISPOSTA = 201; }")
        await R.evaluate("() => { delete localStorage._permesso; window.dispatchEvent(new Event('fm-sync')); }"); await R.wait_for_timeout(300); await R.evaluate("() => { localStorage._rispondi = 'denied'; }"); await R.click('#fmCorpo [data-a=attiva]'); await dice(R, 'permesso non concesso', 'permesso negato'); # un permesso negato non si può più chiedere: si dà nelle Impostazioni dell'iPhone, e tornando nell'app il telefono si iscrive da solo
        await R.evaluate("() => { localStorage._permesso = 'granted'; document.dispatchEvent(new Event('visibilitychange')); return FM.sync(); }"); atteso(await finche(R, "() => FM.campanello.acceso()", None, 5000), 'permesso dato dalle Impostazioni: riprende da solo'); await R.wait_for_timeout(300)

        # 6. chi lo riceve: solo chi ha i Messaggi, con chi deve ancora attivarlo
        await B.evaluate("() => FM.sync()"); await attiva(B); await allinea(R); await R.wait_for_timeout(300); chi = await R.evaluate("() => [...document.querySelectorAll('#fmCorpo .row')].map(x => x.innerText.replace(/\\s+/g, ' ').trim())")
        atteso(any(NOMI['b'] in x and '✓ attivo' in x for x in chi) and any(NOMI['c'] in x and 'da attivare' in x for x in chi) and any('✓ attivo' in x and '(tu)' in x for x in chi) and not any(NOMI['d'] in x for x in chi), f'chi lo riceve: {chi}')
        t = await testo(R); atteso(all(x in t for x in ('lo chiede da sola', 'una volta al giorno finché non si risponde', 'la frase scelta')) and 'No, grazie' in t and 'Ognuno lo attiva' not in t and 'Nuovo messaggio in famiglia' not in t and 'il nome di chi scrive' in t, f'collegato: dice che cosa arriva e che ogni app lo chiede da sé: {t[:900]}')
        # le due impostazioni dell'iPhone che possono far tardare un avviso, e dove stanno: l'app non le può cambiare
        atteso(all(x in t for x in ('arriva tardi o non suona', 'Riepilogo programmato', 'Full immersion', 'Consenti notifiche da')), f'che cosa guardare sull\'iPhone di chi non lo sente: {t[-900:]}')

        # 7. l'altro dispositivo di Regia non ha ancora letto lo spazio: aprire lì la pagina non scollega niente, e collegare lo stesso indirizzo non cambia la chiave a tutti. Poi trova tutto collegato
        k = await R.evaluate("() => FM.mio().campanello.k"); I, eI = await regia(b, cfg=await R.evaluate("() => { const k = Object.keys(localStorage).find(x => x.endsWith('cfg') && /fm-r/.test(x)); return [k, localStorage.getItem(k)]; }"))
        IND = "delete FM.mio().campanello; localStorage.setItem('fm-r-vistoR', '0');" # l'iPad com'è prima di leggere quello che ha scritto l'iPhone
        await stacca(I); await I.evaluate("() => { " + IND + " }"); await pagina(I); atteso(await I.query_selector('#cpU') is not None, 'l\'iPad ancora non lo sa'); await riattacca(I); await allinea(I, R, I); atteso(await R.evaluate("() => [FM.campanello.collegato(), FM.mio().campanello.k]") == [True, k] and await I.evaluate("() => FM.campanello.collegato()"), 'aprire la pagina sull\'iPad non scollega il campanello')
        await I.route('https://api.github.com/**', lambda r: r.abort('internetdisconnected')); e = await I.evaluate("u => { " + IND + " return FM.campanello.collega(u).then(() => '', x => x.message); }", CAMPANA); atteso('rete' in e and await I.evaluate("() => !FM.mio().campanello"), f'GitHub non risponde: non si sa se è già collegato dall\'altro, e una chiave nuova zittirebbe tutti. Non collega, e lo dice: {e}'); await I.unroute('https://api.github.com/**')
        await I.evaluate("u => { " + IND + " return FM.campanello.collega(u); }", CAMPANA); atteso(await I.evaluate("() => FM.mio().campanello.k") == k, 'e collegando lo stesso servizio dall\'iPad la chiave resta quella: nessuno deve iscriversi di nuovo'); await allinea(R)
        await pagina(I); atteso('Campanello collegato' in await testo(I), f'l\'iPad: {(await testo(I))[:200]}')
        await R.evaluate("() => { const r = [false, true]; window.confirm = () => r.shift(); }"); await R.click('#fmCorpo [data-a=scollega]'); await R.wait_for_timeout(200); atteso('Campanello collegato' in await testo(R), 'ci ha ripensato')
        await R.click('#fmCorpo [data-a=scollega]'); atteso(await finche(R, "() => !!document.querySelector('#fmCorpo #cpU')", None, 3000), 'scollegato: torna il posto per l\'indirizzo'); await allinea(R, B); CF['viste'].clear(); await manda(R, 'Ci siete?'); await B.evaluate("() => FM.sync()"); await R.wait_for_timeout(500)
        atteso(not CF['viste'] and not await B.evaluate("() => FM.campanello.acceso()"), 'scollegato non suona nessuno'); await pagina(R); await scrivi(R, CAMPANA); atteso(await finche(R, "() => /Campanello collegato/.test(document.querySelector('#fmCorpo').innerText)", None, 6000) and await R.evaluate("() => FM.mio().campanello.k") == k, 'ricollegato, con la stessa chiave')

        # 8. nessuno ha i Messaggi, o la famiglia non è ancora collegata: lo dice. Nomi strani restano testo
        await R.evaluate("() => { FM.nomiRegia ? 0 : 0; FM.impostaNome('b', '<img src=x onerror=window._male=1>'); return FM.sync(); }"); await pagina(R); await R.wait_for_timeout(300); atteso(await R.evaluate("() => !window._male && !document.querySelector('#fmCorpo img[src=x]')"), 'un nome strano resta testo')
        N, eN = await ctx3(b); await N.goto('http://localhost:8766/muoviti/'); await N.wait_for_timeout(900); await N.evaluate(TOGLI); await pagina(N); atteso('Collegamenti' in await testo(N) and await N.query_selector('#cpU') is None, f'senza la famiglia: {(await testo(N))[:200]}')
        print('errori', eR, eB, eC, eI, eN); await b.close()
asyncio.run(main())
