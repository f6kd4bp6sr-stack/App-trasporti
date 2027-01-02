"""Campanello · quando GitHub inciampa (2/1/2027). Un messaggio passa dallo spazio di famiglia prima di far suonare: quello che va storto lì lo può far tardare, non fermare.
- una richiesta rimasta appesa si lascia perdere dopo dodici secondi e si rifà subito, con il quadruplo del tempo, per le linee lente o «morte»; tornando nell'app dopo più di cinque secondi, subito;
- un inciampo che passa da solo (GitHub occupato o in errore, un attimo senza rete) si riprova dopo due, quattro e otto secondi, se qualcosa aspetta di partire; poi ai controlli di sempre. Un no vero non si riprova;
- le pulizie dello spazio non fanno aspettare il campanello; un orologio indietro non fa nascere messaggi «già letti»."""
import os, time
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
API, U = 'https://api.github.com/**', re.compile(r'^https://[^/]*workers\.dev')
AVANTI = "s => { window._ora = window._ora || Date.now.bind(Date); window._piu = (window._piu || 0) + s * 1000; Date.now = () => _ora() + _piu; }" # passano «s» secondi e i timer del telefono non se ne accorgono (l'iPhone li ferma)
FASI = "() => { window._fasi = []; addEventListener('fm-sync', () => _fasi.push(FM.stato.fase + (FM.stato.err ? ': ' + FM.stato.err : ''))); }"
META = """x => { const f = window.fetch; window.fetch = (u, o) => { window.fetch = f; const s = o && o.signal; return Promise.resolve(new Response(new ReadableStream({ start(c) { c.enqueue(new TextEncoder().encode('{"files":'));
  if (s) s.addEventListener('abort', () => c.error(new DOMException('', 'AbortError'))); } }), { status: 200 })); }; FM.invia(x); }""" # la risposta comincia e si ferma a metà
async def via(P, s): # mette via l'app e ci torna dopo «s» secondi
    await P.evaluate(ESCE); await P.evaluate(AVANTI, s); await P.evaluate("() => { delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); }")
async def allinea(*pp): # come in chat.py, ma un controllo che non finisce mai fa fallire la prova invece di fermarla
    for p in pp: await p.evaluate("() => Promise.race([FM.sync(), new Promise(ok => setTimeout(ok, 3000))])"); await p.wait_for_timeout(150)
class Inciampo:
    """le richieste di un telefono a GitHub: quando sono partite, e che cosa gli succede (fai: [metodo, che cosa, quante volte]; senza, risposta vera)"""
    def __init__(t, P): t.P, t.viste, t.fai, t.libera = P, [], [], asyncio.Event()
    async def metti(t): await t.P.route(API, t.gira); return t
    async def gira(t, route):
        m = route.request.method; cosa = next((f for f in t.fai if f[0] == m and f[2]), None); t.viste.append((time.monotonic(), m))
        if not cosa or cosa[1] == 'vera':
            if cosa: cosa[2] -= 1
            return await route.fallback()
        cosa[2] -= 1
        try:
            if cosa[1] == 'appesa': await t.libera.wait(); return await route.abort()
            if cosa[1] == 'cade': return await route.abort('connectionreset')
            if cosa[1] == 'lenta': await asyncio.sleep(2); return await route.fallback()
            if cosa[1] == 'pagina': return await route.fulfill(status=200, content_type='text/html', body='<!doctype html><title>Accedi alla rete</title>')
            await route.fulfill(status=cosa[1], json={'message': 'Gist cannot be updated.'})
        except Exception: pass # l'app l'ha già lasciata perdere
    def quante(t, m, da=0): return [x for x, y in t.viste if y == m][da:]
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); T, E = {}, []
        for k in 'bcde': T[k], e = await persona(b, R, k); E += [e]
        B, C, D, H = [T[k] for k in 'bcde']; tutti = (R, B, C, D, H); await allinea(*tutti); await collega(b, R); await allinea(B, C, D, H)
        for P in tutti: await attiva(P); await altrove(P); await P.evaluate(FASI)
        await allinea(*tutti, R); await suonate(); I = {P: await Inciampo(P).metti() for P in tutti}

        # 1. insieme: a Bice il controllo resta appeso (a Elena due volte di fila), a Carlo GitHub dice sempre «occupato», a Dario «non hai il permesso»; a Marco cade la rete una volta, e poi GitHub ha un guasto
        I[B].fai, I[H].fai, I[C].fai, I[D].fai, I[R].fai = [['GET', 'appesa', 1]], [['GET', 'appesa', 2]], [['PATCH', 409, 99]], [['PATCH', 403, 99]], [['PATCH', 'cade', 1], ['PATCH', 502, 1]]
        await C.evaluate("() => { const st = window.setTimeout; window._attese = []; window.setTimeout = function (f, ms) { if (f === FM.sync && ms > 1300) _attese.push(Math.round(ms)); return st.apply(this, arguments); }; }")
        t0 = time.monotonic(); [await P.evaluate("x => { _fasi.length = 0; FM.invia(x); }", x) for P, x in ((H, 'da Elena'), (B, 'da Bice'), (C, 'da Carlo'), (D, 'da Dario'), (R, 'da Marco'))]; quando = {}
        while time.monotonic() - t0 < 18:
            s, = await suonate(C); u, = await suonate(B); [quando.setdefault(x['da'], round(time.monotonic() - t0, 1)) for x in s + u]; await R.wait_for_timeout(250)
        atteso(12 <= quando.get('Bice', 99) < 15, f'un controllo appeso non ferma il messaggio: suona dopo {quando.get("Bice")} s'); atteso(3.5 < quando.get('Marco', 99) < 11, f'rete caduta e poi un guasto: due nuovi tentativi, suona dopo {quando.get("Marco")} s')
        f = await B.evaluate('() => _fasi'); atteso(f and all(x == 'ok' for x in f), f'la prima attesa andata a vuoto non è ancora «manca la rete»: {f}')
        q = I[C].quante('PATCH'); g = [round(y - x, 1) for x, y in zip(q, q[1:])]; atteso(len(q) == 4 and 1.3 < g[0] < 3.4 and 2.7 < g[1] < 6 and 5.5 < g[2] < 11.5 if len(q) == 4 else False, f'GitHub occupato: si riprova dopo due, quattro e otto secondi circa, e poi si aspetta il controllo di sempre: {g}')
        a = await C.evaluate('() => _attese'); atteso(len(a) == 3, f'tre tentativi di corsa, e nessun altro già in programma: {a}')
        atteso(len(I[D].quante('PATCH')) == 1, f'un no vero non si riprova subito: {len(I[D].quante("PATCH"))}'); atteso('Carlo' not in quando and 'Dario' not in quando, f'chi non è arrivato non suona: {quando}')
        # passato l'inciampo suona; un messaggio nuovo ha di nuovo i suoi tentativi
        I[C].fai, I[D].fai = [], []; await allinea(C, D); await C.wait_for_timeout(400); s, = await suonate(B); atteso(sorted(x['da'] for x in s) == ['Carlo', 'Dario'], f'GitHub torna a posto: {[x["da"] for x in s]}')
        for guaio in (['PATCH', 409, 1], ['GET', 'pagina', 1]): # occupato, o una pagina qualunque al posto dei dati
            I[C].fai = [guaio]; t1 = time.monotonic(); await C.evaluate("() => { FM.invia('Ancora io'); }"); ok = False
            while not ok and time.monotonic() - t1 < 5: await C.wait_for_timeout(200); s, = await suonate(B); ok = bool(s)
            atteso(ok and 1 < time.monotonic() - t1 < 4, f'{guaio[1]} una volta: suona dopo {round(time.monotonic() - t1, 1)} s')
        # quello che non aspetta nessuno (una lettura) non si riprova di corsa: i numeri sul telefono ci sono già
        await allinea(B); n = len(I[B].viste); I[B].fai = [['GET', 502, 1]]; await B.evaluate("() => { FM.sync(); }"); await B.wait_for_timeout(3000); atteso(len(I[B].viste) == n + 1, f'un controllo andato male senza niente da mandare aspetta quello dopo: {len(I[B].viste) - n}')

        # 2. l'invio di Bice resta appeso e lei mette via l'app: quando torna, un minuto dopo, non si aspetta più. E la pagina non dice che manca la rete
        await allinea(B); await suonate(); await B.evaluate("() => { _fasi.length = 0; }"); I[B].fai = [['PATCH', 'appesa', 1]]; await B.evaluate("() => { FM.invia('Resto appesa'); }"); await B.wait_for_timeout(600); atteso((await suonate(C)) == [[]], 'l\'invio è appeso')
        await via(B, 60); await B.wait_for_timeout(1200); s, = await suonate(C); atteso(len(s) == 1, f'tornata nell\'app il messaggio parte subito: {len(s)}'); f = await B.evaluate('() => _fasi'); atteso(f and all(x == 'ok' for x in f), f'senza dire che manca la rete: {f}')
        # un'assenza di un attimo non butta via una richiesta che sta arrivando
        await allinea(B); n = len(I[B].quante('GET')); I[B].fai = [['GET', 'lenta', 1]]; await B.evaluate("() => { FM.sync(); }"); await B.wait_for_timeout(200); await via(B, 2); await B.wait_for_timeout(1000); atteso(len(I[B].quante('GET', n)) == 1, f'via per due secondi: {len(I[B].quante("GET", n))} richieste'); await B.wait_for_timeout(1600)

        # 3. insieme, senza che l'iPhone dica che si è tornati nell'app: al controllo dell'orologio (ogni dieci secondi) si chiude quello che ha passato il suo tempo
        I[B].fai = [['GET', 'appesa', 1]]; nB = len(I[B].quante('GET')); await B.evaluate("() => { FM.invia('Appesa in silenzio'); }"); await C.evaluate(META, 'A metà'); await B.wait_for_timeout(300)
        # intanto: al campanello di Dario il servizio non risponde, e a Marco risponde tardi; tutti e due mettono via l'app per un minuto
        tardi = asyncio.Event(); resta = {D: 1, R: 1}
        async def mai(route):
            if resta[D] and json.loads(route.request.post_data or '{}').get('b'): resta[D] = 0; await tardi.wait(); return await route.abort()
            await route.fallback()
        async def dopo(route):
            if resta[R] and json.loads(route.request.post_data or '{}').get('b'): resta[R] = 0; await asyncio.sleep(2.2)
            await route.fallback()
        await D.context.route(U, mai); await R.context.route(U, dopo)
        await suonate(); await manda(D, 'Da Dario'); await manda(R, 'Da Marco'); await D.wait_for_timeout(500); await via(D, 60); await via(R, 60)
        atteso(len(I[H].quante('GET')) == 2, f'la seconda attesa di Elena è più lunga: {len(I[H].quante("GET"))} letture in {round(time.monotonic() - t0)} s')
        ora = time.monotonic() - t0; [await P.evaluate(AVANTI, n) for P, n in ((B, 13), (C, 61), (H, max(0, 61 - ora)))]; await R.wait_for_timeout(13500) # la seconda attesa di Elena è cominciata al dodicesimo secondo e dura quarantotto
        nomi = ('Marco', 'Bice', 'Carlo', 'Dario', 'Elena')
        conti = {n: sorted(x['da'] for x in s) for n, s in zip(nomi, await suonate(*tutti))}; atteso(all(v == sorted(set(nomi) - {k}) for k, v in conti.items()), f'suonano tutti, una volta a testa, anche per chi aveva il campanello appeso o in ritardo: {conti}')
        f = await H.evaluate('() => _fasi'); atteso(len([x for x in f if 'manca la rete' in x]) == 1 and f[-1] == 'ok', f'alla seconda attesa a vuoto si dice, e poi passa: {f}'); tardi.set()
        for P in tutti: await P.evaluate("() => { if (window._ora) { Date.now = _ora; _piu = 0; } }")
        await D.context.unroute(U, mai); await R.context.unroute(U, dopo)

        # 4. le pulizie vengono dopo: un invito di collegamento scaduto nello spazio si toglie con una richiesta sua, e se quella resta appesa il campanello non se ne accorge
        gid = await B.evaluate('() => FM.cfg().gist'); await allinea(B); await suonate(); G[gid]['inv-c.fmi'] = {'content': 'FMI.1700000000000.xxx'}; I[B].fai = [['PATCH', 'vera', 1], ['PATCH', 'appesa', 1]]
        await B.evaluate("() => { FM.invia('Prima il campanello'); }"); await B.wait_for_timeout(900); s, = await suonate(C); atteso(len(s) == 1 and 'inv-c.fmi' in G[gid], f'le pulizie sono appese e il campanello è già suonato: {len(s)}')
        await via(B, 30); await B.wait_for_timeout(900); await allinea(B); atteso('inv-c.fmi' not in G[gid], 'e poi si puliscono'); await B.evaluate("() => { Date.now = _ora; _piu = 0; }")

        # 5. l'orologio di Carlo è indietro di due minuti: quello che scrive dopo un messaggio già letto da tutti è comunque nuovo, e non risulta «scritto» prima
        await allinea(R, B, C); await R.evaluate("() => { FM.invia('Scrivo con l\\'ora giusta'); }"); await allinea(R, B, C); await chat(B)
        for _ in range(8): # i messaggi sono tanti: si scorre finché non sono passati tutti
            if await finche(B, "() => FM.nonLetti() === 0", None, 500): break
            await B.evaluate("() => { const g = document.querySelector('[data-a=giu]'); if (g) g.click(); }"); await B.wait_for_timeout(500)
        atteso(await B.evaluate('() => FM.nonLetti()') == 0, 'letti tutti'); await altrove(B); await B.wait_for_timeout(900); await allinea(B, C); await suonate()
        await C.evaluate("() => { const o = Date.now.bind(Date); Date.now = () => o() - 120000; }"); await C.evaluate("() => { FM.invia('Uno'); FM.invia('Due'); }"); await C.wait_for_timeout(900); s, = await suonate(B); await allinea(B); m = await B.evaluate("() => FM.messaggi().slice(-3).map(m => [m.x, m.t, !!m.s])")
        atteso(len(s) == 1 and s[0]['n'] == 2 and await B.evaluate('() => FM.nonLetti()') == 2, f'orologio indietro: suona e si conta: {[x["n"] for x in s]} {await B.evaluate("() => FM.nonLetti()")} {await B.evaluate("() => [FM.stato.fase, FM.stato.err]")}'); atteso([x[0] for x in m] == ['Scrivo con l\'ora giusta', 'Uno', 'Due'] and m[0][1] < m[1][1] < m[2][1] and not m[1][2] and not m[2][2], f'e resta in ordine: {m}')
        [x.libera.set() for x in I.values()]
        print('errori', eR, *E, round(time.monotonic() - t0), 's'); await b.close()
asyncio.run(main())
