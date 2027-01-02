"""Campanello · la strada fino ad Apple (2/1/2027). Chi scrive parla col servizio un telefono alla volta, tutti insieme, e per ognuno tiene il conto:
- un telefono che non risponde non fa aspettare gli altri, né fa suonare due volte chi l'avviso ce l'ha già;
- se la risposta non torna mai non si sa com'è andata: prima di rimandare la busta si chiede al servizio se c'è, così lo stesso avviso non arriva venti volte; e dopo sei partenze senza notizie basta;
- un rifiuto di Apple, qualunque numero abbia, non è una consegna: si riprova, tranne quando dice che quel telefono non è più iscritto;
- chiudere l'app con la richiesta in volo non perde l'avviso; e se il messaggio è già arrivato il campanello non aspetta che torni GitHub."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
U = re.compile(r'^https://[^/]*workers\.dev')
AVANTI = "m => { window._ora = window._ora || Date.now.bind(Date); window._piu = (window._piu || 0) + m * 60000; Date.now = () => _ora() + _piu; return FM.sync(); }"
RESTA = "k => JSON.parse(localStorage['fm-' + k + '-suona'] || '{}')"
def sole_buste(route): return bool(json.loads(route.request.post_data or '{}').get('b'))
async def persa(route): # il servizio riceve e consegna, ma la sua risposta non torna
    await chiedi(CF['O'], route.request.post_data or '', route.request.method); await route.abort()
async def persa_busta(route): # alla domanda «ci sei?» risponde, per le buste no
    if sole_buste(route): return await persa(route)
    await route.fallback()
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=['--proxy-server=http://127.0.0.1:9']); R, eR = await regia(b); T, E = {}, []
        for k in 'abcdef': T[k], e = await persona(b, R, k); E += [e]
        await allinea(R, *T.values()); await collega(b, R); await allinea(*T.values()); B, C = T['b'], T['c']
        for P in (R, *T.values()): await attiva(P); await altrove(P)
        await allinea(R, *T.values(), R, B); await suonate(); O = CF['O']; altri = [R] + [T[k] for k in 'acdef']; CF['viste'].clear()

        # 1. una richiesta per telefono, con dentro una busta sola
        await manda(B, 'Arrivo'); await B.wait_for_timeout(700); q = [json.loads(v['corpo'])['b'] for v in CF['viste']]; atteso(sorted(len(x) for x in q) == [1] * 6, f'sei telefoni, sei richieste con una busta: {[len(x) for x in q]}')
        s = await suonate(*altri); atteso([len(x) for x in s] == [1] * 6, f'un avviso a testa: {[len(x) for x in s]}'); atteso(await B.evaluate(RESTA, 'b') == {}, f'consegnati: niente da riprovare: {await B.evaluate(RESTA, "b")}')

        # 2. Apple rifiuta una volta, a ognuno con un numero diverso (0: il servizio non riesce a parlare con Apple): nessun avviso va perso, e a nessuno ne arrivano due
        no = [400, 403, 413, 429, 500, 0]; ind = [(await telefono(P))['e'] for P in altri]
        await O.evaluate("([i, n]) => { window._no = Object.fromEntries(i.map((x, j) => [x, n[j]])); RISPOSTA = u => { const s = _no[u]; if (s === undefined) return 201; delete _no[u]; if (!s) throw new TypeError('rete'); return s; }; }", [ind, no])
        await manda(B, 'Chi viene?'); await B.wait_for_timeout(700); s = await suonate(*altri); atteso([len(x) for x in s] == [1] * 6 and len((await B.evaluate(RESTA, 'b')).popitem()[1]) == 6, f'rifiutati tutti: {[len(x) for x in s]} {await B.evaluate(RESTA, "b")}')
        await B.wait_for_timeout(3800); s = await suonate(*altri); atteso([len(x) for x in s] == [1] * 6 and await B.evaluate(RESTA, 'b') == {}, f'dopo tre secondi suonano tutti, una volta: {dict(zip(no, [len(x) for x in s]))} {await B.evaluate(RESTA, "b")}')
        await O.evaluate("() => { RISPOSTA = 201; }")

        # 3. Apple tiene appesa la busta di uno solo: gli altri suonano subito, una volta sola
        await O.evaluate("e => { window._vera = window.fetch; window.fetch = async (u, o) => { const r = await _vera(u, o); if (String(u) === e) await new Promise(ok => { (window._appese = window._appese || []).push(ok); }); return r; }; }", ind[0])
        await manda(B, 'Uno solo appeso'); await B.wait_for_timeout(700); s = await suonate(*altri[1:]); r = await B.evaluate(RESTA, 'b'); atteso([len(x) for x in s] == [1] * 5 and len(r) == 1 and len(list(r.values())[0]) == 1, f'gli altri hanno già suonato, resta uno solo: {[len(x) for x in s]} {r}')
        await B.wait_for_timeout(4500); await allinea(B); s = await suonate(*altri[1:]); atteso([len(x) for x in s] == [0] * 5, f'e non risuonano per colpa sua: {[len(x) for x in s]}')
        await O.evaluate("() => { window.fetch = _vera; _appese.forEach(f => f()); }"); await B.wait_for_timeout(400); atteso(await B.evaluate(RESTA, 'b') == {}, f'tornata la risposta è a posto: {await B.evaluate(RESTA, "b")}'); await suonate()

        # 4. il servizio consegna ma nessuna risposta torna, nemmeno a «ci sei?»: lo stesso avviso arriva una volta sola, per un giorno intero, anche entrando e uscendo dall'app
        await B.context.route(U, persa); await manda(B, 'Esco adesso'); await B.wait_for_timeout(4200); n = len((await suonate(C))[0])
        for m in (1, 3, 5, 10, 20, 40, 60, 60, 60, 300): await B.evaluate(AVANTI, m); await B.wait_for_timeout(120)
        for _ in range(3): await B.evaluate(ESCE); await B.wait_for_timeout(200); await B.evaluate(RIENTRA); await B.wait_for_timeout(150)
        tot = n + len((await suonate(C))[0]); atteso(n == 1 and tot == 1, f'nei primi secondi {n}, in nove ore {tot}'); atteso(len(await B.evaluate(RESTA, 'b')) == 1, 'e resta da riprovare')
        # «ci sei?» riceve risposta, la busta no: si riprova, ma non all'infinito
        await B.context.unroute(U, persa); await B.context.route(U, persa_busta)
        for m in [61] * 8: await B.evaluate(AVANTI, m); await B.wait_for_timeout(250)
        v = len((await suonate(C))[0]); atteso(v == 5 and await B.evaluate(RESTA, 'b') == {}, f'sei partenze in tutto senza sapere com\'è andata, poi basta: {1 + v} {await B.evaluate(RESTA, "b")}')
        await B.context.unroute(U, persa_busta)
        # il servizio spento per mezza giornata non consuma le sei volte: quando torna, suona
        CF['giù'] = True; await B.evaluate("() => { Date.now = _ora; _piu = 0; }"); await manda(B, 'Servizio spento'); await B.wait_for_timeout(3600)
        for m in [61] * 9: await B.evaluate(AVANTI, m); await B.wait_for_timeout(120)
        CF['giù'] = False; await suonate(); await B.evaluate(AVANTI, 61); await B.wait_for_timeout(700); s = await suonate(*altri); atteso([len(x) for x in s] == [1] * 6 and await B.evaluate(RESTA, 'b') == {}, f'tornato il servizio dopo mezza giornata: {[len(x) for x in s]} {await B.evaluate(RESTA, "b")}')
        # e non le consuma Apple che dice di no per ore: quelle buste, di certo, non sono arrivate
        await O.evaluate("() => { RISPOSTA = 503; }"); await B.evaluate("() => { Date.now = _ora; _piu = 0; }"); await manda(B, 'Apple dice di no'); await B.wait_for_timeout(3600)
        for m in [61] * 9: await B.evaluate(AVANTI, m); await B.wait_for_timeout(120)
        await O.evaluate("() => { RISPOSTA = 201; }"); await suonate(); await B.evaluate(AVANTI, 61); await B.wait_for_timeout(700); s = await suonate(*altri); atteso([len(x) for x in s] == [1] * 6 and await B.evaluate(RESTA, 'b') == {}, f'tornata Apple dopo mezza giornata: {[len(x) for x in s]} {await B.evaluate(RESTA, "b")}')
        await B.evaluate("() => { Date.now = _ora; _piu = 0; }")

        # 5. la prima richiesta resta appesa e poi cade; intanto ne è partita una seconda, che diceva già tutto: nessun avviso uguale
        prima, libera = {'n': 6}, asyncio.Event()
        async def appesa(route):
            if prima['n'] and sole_buste(route): prima['n'] -= 1; await libera.wait(); return await route.abort('connectionreset')
            await route.fallback()
        await B.context.route(U, appesa); await manda(B, 'Uno'); await B.wait_for_timeout(400); await manda(B, 'Due'); await B.wait_for_timeout(600); s = await suonate(*altri); atteso([len(x) for x in s] == [1] * 6 and all(x[0]['n'] >= 2 for x in s), f'«Due» porta anche «Uno»: {[len(x) for x in s]}')
        libera.set(); await B.wait_for_timeout(4300); await allinea(B); s = await suonate(*altri); atteso([len(x) for x in s] == [0] * 6 and await B.evaluate(RESTA, 'b') == {}, f'caduta la prima richiesta, niente doppioni: {[len(x) for x in s]} {await B.evaluate(RESTA, "b")}'); await B.context.unroute(U, appesa)

        # 6. il messaggio è arrivato, il servizio ha un momento di no e intanto GitHub è giù: il campanello non lo aspetta
        async def giu(route): await route.fulfill(status=503, body='')
        CF['giù'] = True; await manda(B, 'Il servizio ha un momento di no'); await B.wait_for_timeout(500); await B.context.route('https://api.github.com/**', giu); await B.wait_for_timeout(3300); CF['giù'] = False; await suonate()
        await B.evaluate(ESCE); await B.wait_for_timeout(700); s = await suonate(*altri); atteso([len(x) for x in s] == [1] * 6, f'messa via l\'app, suona senza GitHub: {[len(x) for x in s]}'); await B.evaluate("() => { delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); }"); await B.context.unroute('https://api.github.com/**', giu); await allinea(B)

        # 7. l'app si chiude con le richieste in volo, e quelle cadono: riaprendola gli altri suonano. Chi intanto ha già letto no
        volo, cade = {'n': 0}, asyncio.Event()
        async def cadono(route):
            volo['n'] += 1; await cade.wait()
            try: await route.abort('connectionreset')
            except Exception: pass
        await B.context.route(U, cadono); Z = await B.context.new_page(); await Z.goto('http://localhost:8766/strumenti/vuota.html'); await manda(B, 'Parto ora')
        for _ in range(60):
            if volo['n'] == 6: break
            await Z.wait_for_timeout(50)
        ctxB = B.context; await B.close(); cade.set(); await Z.wait_for_timeout(300); await ctxB.unroute(U, cadono); await suonate()
        await allinea(C); await chat(C); await finche(C, "() => FM.nonLetti() === 0"); await C.wait_for_timeout(900); await allinea(C)
        B = await ctxB.new_page(); await B.goto('http://localhost:8766/family/b/'); await finche(B, "() => window.FM && FM.stato.fase === 'ok'", None, 12000); await B.evaluate(TOGLI); await B.wait_for_timeout(1200); s = await suonate(*altri)
        atteso([len(x) for x in s] == [1, 1, 0, 1, 1, 1], f'riaperta l\'app suonano quelli che non hanno letto: {[len(x) for x in s]}'); atteso(await B.evaluate(RESTA, 'b') == {}, f'e basta così: {await B.evaluate(RESTA, "b")}')
        # la lista com'era nella versione di prima (1, oppure un elenco di telefoni) si legge ancora
        await allinea(R); await suonate(); d = await B.evaluate("() => Object.keys(FM.mio().push)[0]"); chi = await B.evaluate("async () => { const m = FM.mio().msgs.slice(-1)[0], a = Object.entries(JSON.parse(localStorage['fm-b-tutti']).a.push)[0][0]; localStorage['fm-b-suona'] = JSON.stringify({ [m.id]: [a] }); await FM.sync(); return a; }"); await B.wait_for_timeout(600); s = await suonate(*altri)
        atteso([len(x) for x in s] == [0, 1, 0, 0, 0, 0], f'un elenco della versione di prima: suona solo quel telefono: {[len(x) for x in s]} {chi} {d}')

        # 8. quattro messaggi di fila mentre Apple tarda: il browser tiene in volo al più 64 KB di richieste capaci di andare avanti ad app chiusa, e rifiuta quelle di troppo. Le ultime partono senza quel permesso, e suonano anche loro
        await O.evaluate("() => { window._vera = window.fetch; window._appese = []; window.fetch = async (u, o) => { const r = await _vera(u, o); await new Promise(ok => _appese.push(ok)); return r; }; }")
        await B.evaluate("() => { const f = window.fetch; window._volo = []; window.fetch = function (u, o) { if (/workers\\.dev/.test(u)) _volo.push([o.body.length, !!o.keepalive]); return f.apply(this, arguments); }; }")
        for n in range(1, 5): await manda(B, f'Di fila {n}'); await finche(B, "n => _volo.length >= n", 6 * n, 4000)
        await B.wait_for_timeout(500); v = await B.evaluate('() => _volo'); con, senza = [n for n, k in v if k], [n for n, k in v if not k]; s = await suonate(*altri)
        atteso(len(v) == 24 and [len(x) for x in s] == [4] * 6, f'quattro messaggi a sei telefoni: {len(v)} richieste, arrivate {[len(x) for x in s]}'); atteso(sum(con) < 64000 and len(con) >= 15 and senza, f'in volo con quel permesso meno di 64 KB: {len(con)} per {sum(con)} byte, le altre {len(senza)} senza')
        await O.evaluate("() => { window.fetch = _vera; _appese.forEach(f => f()); }"); await B.wait_for_timeout(900); s = await suonate(*altri); atteso(await B.evaluate(RESTA, 'b') == {} and [len(x) for x in s] == [0] * 6, f'arrivate tutte, una volta: {[len(x) for x in s]} {await B.evaluate(RESTA, "b")}')
        # tornate le risposte il posto è di nuovo libero
        await B.evaluate("() => { _volo.length = 0; }"); await manda(B, 'E ancora'); await finche(B, "() => _volo.length >= 6", None, 4000); atteso(await B.evaluate('() => _volo.length === 6 && _volo.every(x => x[1])'), 'finite quelle di prima, le nuove hanno di nuovo il permesso')
        print('errori', eR, *E); await b.close()
asyncio.run(main())
