"""Campanello · le cose che arrivano tardi (2/1/2027).
- Una scrittura data per persa arriva a GitHub dopo quella rifatta, e rimette il file com'era: passato un minuto il telefono se ne accorge e lo riscrive, e nessuno perde l'ultimo messaggio. Prima no: può essere
  una copia vecchia che GitHub dà per qualche secondo.
- Un telefono nuovo, con le prime due letture finite male: l'app continua da sola, e chi aspetta legge com'è andata davvero.
- La busta che parte mentre una correzione aspetta la rete conta anche il messaggio corretto, che là è ancora da leggere; lo stesso la «Prova» di Regia."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
API = 'https://api.github.com/**'
SVELTO = "(() => { const st = window.setTimeout; window.setTimeout = (f, ms, ...a) => st(f, ms >= 5000 ? ms / 20 : ms, ...a); })()"
TESTI = "() => FM.messaggi().map(m => m.x)"
ATTESA = "() => localStorage['fm-c-attesa'] || '{}'"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); D, eD = await persona(b, R, 'd'); await allinea(R, B, C, D, R)
        for P in (R, B, C, D): await altrove(P)
        await collega(b, R); await allinea(B, C, D)
        for P in (R, B, C): await attiva(P)
        await allinea(R, B, C, D, R); await suonate(); gid = await R.evaluate('() => FM.cfg().gist')
        # 1. «Uno»: la scrittura resta per strada. Intanto «Due»: l'app lascia perdere la prima e riscrive tutto. Poi la prima arriva davvero
        persa, cadute, scritte = [], set(), []; C.on('requestfailed', lambda r: cadute.add(r))
        async def rotta(route):
            r = route.request
            if r.method == 'PATCH' and r.url.endswith('/gists/' + gid):
                scritte.append(r)
                if not persa:
                    persa.append(r.post_data)
                    while r not in cadute: await asyncio.sleep(.05)
                    return
            await route.fallback()
        await C.context.route(API, rotta); await C.evaluate(SVELTO); await C.evaluate("() => { FM.invia('Uno'); }"); await C.wait_for_timeout(500); await C.evaluate("() => { FM.invia('Due'); }"); atteso(await finche(C, "() => (localStorage['fm-c-attesa'] || '{}') === '{}' && FM.stato.fase === 'ok'", None, 9000) and len(scritte) > 1, f'la scrittura rifatta riesce: {len(scritte)} {await C.evaluate(ATTESA)}')
        await C.wait_for_timeout(700); await allinea(B, C); atteso(await B.evaluate(TESTI) == ['Uno', 'Due'], f'Bice li ha tutti e due: {await B.evaluate(TESTI)}')
        for k, x in json.loads(persa[0])['files'].items(): G[gid][k] = x
        await allinea(D); atteso(await D.evaluate(TESTI) == ['Uno'], f'arrivata tardi, la prima scrittura ha tolto «Due» (altrimenti questa prova non dice niente): {await D.evaluate(TESTI)}'); n = len(scritte); await allinea(C, C); atteso(len(scritte) == n, f'entro il minuto non riscrive: può essere una copia vecchia di GitHub: {len(scritte) - n}')
        await C.evaluate("() => { const ora = Date.now; Date.now = () => ora() + 61000; }"); await allinea(C, D); atteso(await D.evaluate(TESTI) == ['Uno', 'Due'] and len(scritte) == n + 1, f'passato il minuto lo rimette a posto: {await D.evaluate(TESTI)}, scritture {len(scritte) - n}'); await allinea(C, C); atteso(len(scritte) == n + 1, f'e una volta sola: {len(scritte) - n}'); await C.context.unroute(API, rotta)

        # 2. telefono nuovo: la prima lettura non arriva e chi aspetta esce un momento, la seconda tarda troppo. La terza va
        await assegna(R, 'e'); await allinea(R); link = await R.evaluate("() => FM.linkInstallazione('e')"); E, eE = await ctx(b); await E.context.add_init_script(SVELTO); await E.goto(link); await E.wait_for_timeout(500); await E.click('[data-a=b]'); await E.click('[data-a=ok]'); await E.wait_for_timeout(300); await E.fill('#cod', E.url); letture, giu = [], set(); E.on('requestfailed', lambda r: giu.add(r))
        async def lenta(route):
            r = route.request
            if r.method == 'GET' and r.url.endswith('/gists/' + gid):
                letture.append(r); k = len(letture)
                if k <= 2:
                    while r not in giu: await asyncio.sleep(.05)
                    return
            await route.fallback()
        await E.context.route(API, lenta); await E.evaluate("() => { window._detti = new Set(); setInterval(() => { const e = document.querySelector('#err'); if (e && e.innerText) _detti.add(e.innerText); }, 20); }"); await E.click('[data-a=inc]'); await E.wait_for_timeout(350); await E.evaluate("() => { const ora = Date.now; Date.now = () => ora() - 30000; (" + ESCE + ")(); Date.now = ora; }"); await E.evaluate("() => { delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); }")
        ok = await finche(E, "() => FM.stato.fase === 'ok' && !document.querySelector('[data-a=inc]')", None, 8000); detti = await E.evaluate('() => [..._detti]'); atteso(ok and len(letture) == 3 and not [x for x in detti if 'iuscito' in x], f'primo collegamento con due letture andate male: aperta {ok}, letture {len(letture)}, intanto ha detto {detti}'); await E.context.close()

        # 3. «Ci vediamo ale 8» suona; «Porto il vino» arriva ma la busta no, e la rete cade. Senza rete Carlo corregge il primo: tornata, la busta parte prima della correzione, e Bice ne ha quattro da leggere
        await C.reload(); await finche(C, "() => window.FM && FM.stato.fase === 'ok'", None, 12000); await C.evaluate(TOGLI); await altrove(C); await suonate(); await manda(C, 'Ci vediamo ale 8'); await C.wait_for_timeout(500); s, = await suonate(B); atteso([x['n'] for x in s] == [3], f'la prima: {[x["n"] for x in s]}'); fuori = [False]
        async def rete(route):
            if fuori[0]: return await route.abort('internetdisconnected')
            await route.fallback()
        await C.context.route(API, rete); CF['giù'] = True; await manda(C, 'Porto il vino'); await C.wait_for_timeout(700); fuori[0] = True; await C.context.set_offline(True); await C.evaluate("() => { FM.modificaMsg(FM.mio().msgs.find(m => m.x === 'Ci vediamo ale 8').id, 'Ci vediamo alle 8'); }"); await C.wait_for_timeout(700)
        a = json.loads(await C.evaluate(ATTESA)); atteso(list(v < 0 for v in a.values()) == [True], f'la correzione aspetta la rete: {a}'); await suonate(); CF['giù'] = False; await C.context.set_offline(False); s = []
        for _ in range(12):
            await C.wait_for_timeout(500); s += (await suonate(B))[0]
            if s: break
        atteso(len(s) == 1 and s[0]['n'] == 4 and list(v < 0 for v in json.loads(await C.evaluate(ATTESA)).values()) == [True], f'partita con la correzione ancora in attesa, conta tutti e quattro: {[x["n"] for x in s]}'); fuori[0] = False; await allinea(C, B); atteso(await B.evaluate("() => FM.nonLetti()") == 4, 'davvero da leggere: quattro')
        # la «Prova» di Regia, con una correzione sua che GitHub non prende ancora
        await manda(R, 'Arivo'); await allinea(B); fermo = [True]
        async def ferma(route):
            if fermo[0]: return await route.abort('internetdisconnected')
            await route.fallback()
        await R.context.route(API, ferma); await R.evaluate("() => { FM.modificaMsg(FM.mio().msgs.find(m => m.x === 'Arivo').id, 'Arrivo'); }"); await R.wait_for_timeout(600); await suonate(); await R.evaluate("() => FM.campanello.prova('b')"); s, = await suonate(B); atteso(len(s) == 1 and s[0].get('p') == 1 and s[0]['n'] == 5, f'la prova di Regia dice che là ne aspettano cinque: {[(x.get("p"), x["n"]) for x in s]}'); fermo[0] = False; await allinea(R)
        print('errori', eR, eB, eC, eD, eE); await b.close()
asyncio.run(main())
