import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
"""Messaggi quando la rete va e viene: quello che si vede deve essere vero. Un messaggio scritto senza rete e arrivato in ritardo conta come nuovo per
chi legge, sta nell'ordine in cui è arrivato e dice quando era stato scritto; chi l'ha scritto vede ✓✓ solo quando l'hanno aperto; 🕓 su tutto quello che non
è ancora partito (messaggi, correzioni, proposte, sondaggi); il segno di lettura parte subito; chi riceve il modulo oggi non trova la storia come «da leggere»;
se serve l'aiuto di Marco, c'è scritto."""
ORDINE = "() => FM.messaggi().map(m => m.x)"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c')
        await allinea(R, B, C, R)

        # 1. scritto senza rete dieci minuti fa, arriva dopo che gli altri hanno già letto un messaggio più recente
        await stacca(C); await C.evaluate("() => { FM.invia('Scritto in galleria'); const m = FM.mio().msgs.slice(-1)[0]; m.t -= 600000; }"); await C.wait_for_timeout(800); await chat(C)
        s = await C.evaluate(SEGNO, 'galleria'); atteso('🕓' in s and '✓' not in s, f'senza rete il messaggio aspetta (🕓): {s}')
        await B.evaluate("FM.invia('Scritto dopo, con la rete')"); await B.wait_for_timeout(900); await allinea(R); await chat(R); await altrove(R); await R.wait_for_timeout(900)
        atteso(await R.evaluate("FM.nonLetti()") == 0, 'Marco ha letto quello che c\'era')
        await riattacca(C); await allinea(C); await C.wait_for_timeout(300); await allinea(R, B)
        atteso(await R.evaluate("FM.nonLetti()") == 1, f'il messaggio arrivato in ritardo conta come da leggere: {await R.evaluate("FM.nonLetti()")}')
        o = await R.evaluate(ORDINE); atteso(o == ['Scritto dopo, con la rete', 'Scritto in galleria'], f'sta nell\'ordine in cui è arrivato: {o}')
        await altrove(C); await chat(C); s = await C.evaluate(SEGNO, 'galleria'); atteso(s.startswith('✓') and '✓✓' not in s, f'nessuno l\'ha ancora aperto: una spunta sola: {s}')
        await chat(R); t = await R.evaluate("() => [...document.querySelectorAll('.thread .msg')].pop().innerText"); hh = await C.evaluate("() => { const d = new Date(Date.now() - 600000); return String(d.getHours()).padStart(2, '0'); }")
        atteso(re.search('scritto (ieri )?alle ' + hh + r':\d\d', t), f'dice quando era stato scritto: {t!r}')
        atteso(await R.evaluate("() => { const m = FM.messaggi().slice(-1)[0], v = document.querySelectorAll('.thread .msg'); return v[0].innerText.includes('scritto alle'); }") is False, 'un messaggio partito subito non lo dice')

        # 2. chi legge e chiude subito l'app: chi ha scritto lo sa
        await R.wait_for_timeout(1000); await allinea(C, B); await chat(C); await B.evaluate("FM.sync()"); await chat(B); await B.wait_for_timeout(1300); L = await B.evaluate("FM.mio().lett.tutti"); await altrove(C)
        await allinea(C); atteso(await C.evaluate("t => (((FM.tutti().b || {}).lett || {}).tutti || 0) >= t", L), 'il segno di lettura parte entro un secondo, senza aspettare il minuto')
        await chat(C); s = await C.evaluate(SEGNO, 'galleria'); atteso(s == '✓✓', f'ora l\'hanno letto tutti: {s}'); ora0 = await C.evaluate("() => FM.messaggi().find(m => m.x.includes('galleria')).t")

        # 3. correzione, proposta e sondaggio senza rete: 🕓 anche lì; tornata la rete, la spunta
        await stacca(C); await C.evaluate("() => { const m = FM.mio().msgs.slice(-1)[0]; FM.modificaMsg(m.id, 'Scritto in galleria (corretto)'); }"); await C.wait_for_timeout(800); await chat(C)
        s = await C.evaluate(SEGNO, 'corretto'); atteso('🕓' in s and '✓' not in s, f'correzione non ancora partita: 🕓 {s}')
        await C.evaluate("() => { FM.proponi({ k: 'cena', q: FM.iso(new Date(Date.now() + 2 * 864e5)) + 'T20:00', d: 'da noi' }); FM.sondaggio('Pizza?', ['Sì', 'No']); }"); await C.wait_for_timeout(800); await chat(C)
        v = await C.evaluate("() => [...document.querySelectorAll('.msg.carta')].map(m => (m.querySelector('.sp') || {}).innerText || '')"); atteso(len(v) == 2 and all('🕓' in x for x in v), f'proposta e sondaggio in attesa hanno il segno: {v}')
        await riattacca(C); await allinea(C); await chat(C); v = await C.evaluate("() => [...document.querySelectorAll('.msg.carta .sp')].map(x => x.innerText)"); s = await C.evaluate(SEGNO, 'corretto')
        atteso(len(v) == 2 and all(x == '✓' for x in v) and '🕓' not in s and '✓' in s, f'tornata la rete: spunta su tutto: {v} {s}')
        atteso(await C.evaluate("() => FM.messaggi().find(m => m.x.includes('corretto')).t") == ora0, 'correggere un messaggio già partito non gli cambia l\'ora')
        await allinea(R); atteso(await R.evaluate("() => FM.messaggi().filter(m => m.x.includes('corretto')).length") == 1, 'la correzione arriva, una volta sola')

        # 4. l'invio riesce ma la risposta si perde per strada: niente doppioni, l'ora non cambia due volte, la spunta arriva
        perso = [0]
        async def risposta_persa(route):
            if route.request.method == 'PATCH' and not perso[0]:
                perso[0] = 1; gid = re.search(r'/gists/([^/?]+)', route.request.url).group(1)
                for k, x in json.loads(route.request.post_data)['files'].items():
                    if x is not None: G[gid][k] = x
                return await route.abort('connectionreset')
            return await gh(route)
        await C.route('https://api.github.com/**', risposta_persa); await altrove(C); await C.evaluate("FM.invia('La risposta si perde')"); await C.wait_for_timeout(900); atteso(perso[0] == 1, 'l\'invio è partito e la risposta si è persa')
        await allinea(R); t1 = await R.evaluate("() => (FM.messaggi().find(m => m.x === 'La risposta si perde') || {}).t"); await C.wait_for_timeout(300); await allinea(C, R); await C.unroute('https://api.github.com/**'); await allinea(C, R)
        q = await R.evaluate("() => FM.messaggi().filter(m => m.x === 'La risposta si perde').map(m => m.t)"); await chat(C); s = await C.evaluate(SEGNO, 'si perde'); atteso(q == [t1] and '🕓' not in s and '✓' in s, f'una volta sola, con la stessa ora: {q} {t1} {s}')

        # 5. in coda, app chiusa e riaperta ancora senza rete: resta 🕓 e parte quando si può
        await altrove(C); await stacca(C); await C.evaluate("FM.invia('In coda, app chiusa')"); await C.wait_for_timeout(700); await C.context.set_offline(False); await C.reload(); await C.wait_for_timeout(1300); await C.evaluate(TOGLI); await chat(C)
        s = await C.evaluate(SEGNO, 'app chiusa'); atteso('🕓' in (s or ''), f'dopo aver chiuso e riaperto l\'app aspetta ancora: {s}')
        await C.unroute('https://api.github.com/**'); await allinea(C, R, C); await chat(C); s = await C.evaluate(SEGNO, 'app chiusa'); atteso(await R.evaluate("() => FM.messaggi().filter(m => m.x === 'In coda, app chiusa').length") == 1 and '🕓' not in s, f'e poi parte, una volta sola: {s}')

        # 6. due dispositivi della stessa persona: uno senza rete, l'altro scrive intanto
        k = await R.evaluate("() => { const k = Object.keys(localStorage).find(x => /cfg$/.test(x)); return [k, localStorage.getItem(k)]; }"); I, eI = await regia(b, k); await allinea(R, I, R)
        await altrove(R); await stacca(R); await R.evaluate("FM.invia('dal telefono, senza rete')"); await R.wait_for_timeout(500); await I.evaluate("FM.invia('dal tablet')"); await I.wait_for_timeout(900); await allinea(B); await chat(B); await altrove(B); await riattacca(R); await allinea(R, I, B, R)
        fine = [await P.evaluate("() => FM.messaggi().slice(-2).map(m => m.x)") for P in (R, I, B)]; atteso(all(x == ['dal tablet', 'dal telefono, senza rete'] for x in fine), f'nessuno dei due si perde e l\'ordine è lo stesso ovunque: {fine}')
        atteso(await B.evaluate("FM.nonLetti()") == 1, f'e chi aveva letto il primo trova il secondo da leggere: {await B.evaluate("FM.nonLetti()")}')

        # 7. chi riceve il modulo oggi: vede la conversazione di prima ma non come «da leggere»; il primo messaggio dopo sì
        D, eD = await persona(b, R, 'd'); await allinea(D)
        n = await D.evaluate("FM.messaggi().length"); atteso(n >= 6 and await D.evaluate("FM.nonLetti()") == 0, f'{n} messaggi di prima, nessuno «da leggere»: {await D.evaluate("FM.nonLetti()")}')
        await allinea(B); await B.evaluate("FM.invia('Benvenuto')"); await B.wait_for_timeout(900); await allinea(D); atteso(await D.evaluate("FM.nonLetti()") == 1, 'il primo messaggio dopo conta')

        # 8. gli invii falliscono (GitHub in errore) ma le letture no: quando alla fine parte, dice ancora quando era stato scritto davvero
        async def rifiuta(route): return await (route.fulfill(status=500, json={}) if route.request.method == 'PATCH' else gh(route))
        await D.route('https://api.github.com/**', rifiuta); t0 = datetime.datetime.now(); await D.clock.set_fixed_time(t0); await D.evaluate("() => { FM.invia('Scritto quattro minuti prima'); return FM.sync(); }")
        for k in (1, 2, 3): await D.clock.set_fixed_time(t0 + datetime.timedelta(minutes=k)); await D.evaluate("() => FM.sync()")
        await altrove(D); await chat(D); s = await D.evaluate(SEGNO, 'quattro minuti'); atteso('🕓' in s, f'finché non passa resta in attesa: {s}')
        await D.unroute('https://api.github.com/**'); await D.clock.set_fixed_time(t0 + datetime.timedelta(minutes=4)); await D.evaluate("() => FM.sync()"); await allinea(R); await altrove(R); await chat(R)
        t = await R.evaluate("() => [...document.querySelectorAll('.thread .msg')].find(m => m.innerText.includes('quattro minuti')).innerText"); atteso(re.search('scritto (ieri )?alle ' + t0.strftime('%H:%M'), t), f'dopo tre invii falliti dice ancora l\'ora vera: {t!r}, scritto alle {t0:%H:%M}')

        # 9. se a sistemare deve essere Marco, la riga sopra la casella lo dice invece di promettere che riparte da solo
        def risponde(stato): return lambda r: r.fulfill(status=stato, json={})
        for stato, solo in ((401, False), (404, False), (500, True)):
            await C.route('https://api.github.com/**', risponde(stato)); await C.evaluate("() => FM.sync()"); await chat(C); t = await C.inner_text('.ch-rete'); await C.unroute('https://api.github.com/**')
            atteso(('da solo' in t) is solo and ('Marco' in t) is not solo and 'resta qui' in t, f'errore {stato}: {t!r}')
        await R.route('https://api.github.com/**', risponde(401)); await R.evaluate("() => FM.sync()"); await chat(R); t = await R.inner_text('.ch-rete'); await R.unroute('https://api.github.com/**'); atteso('da solo' not in t and 'Collegamenti' in t, f'nell\'app di Marco: {t!r}')
        print('errori', eR, eB, eC, eI, eD); await b.close()
asyncio.run(main())
