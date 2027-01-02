"""Campanello · il telefono che riceve (2/1/2027). Avvisi veri del browser.
- lo stesso avviso arrivato due volte (la risposta del servizio si era persa), o arrivato quando è già stato letto tutto, si mostra ma non suona di nuovo;
- il tocco sull'avviso porta dove quella cosa si legge: un invito nuovo in Oggi, uno spostato o lontano nel Calendario, un messaggio nei Messaggi. Un tocco segnato in ritardo vale, ma non se intanto
  si sta già usando l'app;
- GitHub può dare per qualche secondo la copia di prima: numero e avviso non spariscono;
- un avviso che l'iPhone non lascia togliere subito si toglie dopo, e una busta di cui il service worker non avvisa l'app la trova l'app da sé."""
import os, copy, time
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
NUOVO = "async ([g, o, altro]) => { const d = new Date(Date.now() + g * 864e5), e = FM.nuovoEvento(Object.assign({ k: 'cena', q: FM.iso(d) + 'T' + o }, altro)); await FM.sync(); return e.id; }"
NUMERO_APP = "() => window._pal.length ? window._pal[window._pal.length - 1] : null"
VEDE = "x => { const e = [...document.querySelectorAll('main *, #fmRegia *')].filter(y => !y.children.length && y.textContent.includes(x)).map(y => y.getBoundingClientRect()).filter(r => r.height > 0 && r.top > 0 && r.bottom < innerHeight); return e.length > 0; }"
LEGGE = "x => { const e = [...document.querySelectorAll('main *, #fmRegia *')].find(y => !y.children.length && y.textContent.includes(x) && y.getBoundingClientRect().height > 0); if (!e) return false; e.scrollIntoView({ block: 'center' }); const r = e.getBoundingClientRect(); return r.top > 0 && r.bottom < innerHeight; }" # c'è, e ci si arriva scorrendo
async def ultimi(T, n=1): return (await T.W.evaluate('_mostrati'))[-n:]
async def segna_tocco(T, dove='', fa=0): await T.Q.evaluate("async ([k, d, fa]) => (await caches.open('fm-campana')).put(k + 'campana-tocco', new Response(Date.now() - fa + d))", [T.scope, dove, fa])
async def tutto_letto(*pp):
    """risponde agli inviti e legge tutto: si riparte da zero"""
    for P in pp:
        await P.evaluate("() => { FM.invitiAperti().forEach(x => FM.rispondiCena(x.id, 'si')); return FM.sync(); }"); await chat(P); await finche(P, "() => FM.nonLetti() === 0"); await altrove(P); await P.wait_for_timeout(200)
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium'); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await schermo(P, 402, 874, 62, 34); await altrove(P)
        await collega(b, R); await allinea(B, C)
        for P in (B, C, R): await attiva(P)
        await allinea(R, B, C, R); T = await Telefono().prepara(B, 'family/b/'); M = await Telefono().prepara(R, 'muoviti/'); K = await Telefono().prepara(C, 'family/c/'); await suonate()

        # 0. (finisce in fondo) l'iPhone non lascia togliere un avviso comparso da meno di trenta secondi: letto il messaggio, l'app ci riprova da sola
        duro = """async () => { const g = self.registration || await navigator.serviceWorker.getRegistration(), nato = Date.now(), v = Object.getPrototypeOf((await g.getNotifications())[0]).close; self._centro = await g.getNotifications(); self._tolte = [];
          _centro.forEach(a => { a.close = () => { const ha = Date.now() - nato; _tolte.push(ha); if (ha > 29000) { _centro = _centro.filter(x => x !== a); v.call(a); } }; }); ServiceWorkerRegistration.prototype.getNotifications = async () => _centro.slice(); }"""
        await manda(R, 'Per Carlo'); await R.wait_for_timeout(500); _, sc = await suonate(T.Q, C); await K.W.evaluate("() => { const m = clients.matchAll; clients.matchAll = async () => []; self._torna = () => { clients.matchAll = m; }; }"); await K.consegna(*sc); await C.evaluate(duro); await K.W.evaluate("async () => { const p = Object.getPrototypeOf((await registration.getNotifications())[0]), v = p.close; p.close = function () { if (Date.now() - this.timestamp > 30000) v.call(this); }; }"); await K.W.evaluate('_torna()'); await allinea(C); await chat(C); await finche(C, "() => FM.nonLetti() === 0"); await altrove(C); t0 = time.monotonic(); await C.wait_for_timeout(300); tolte = await C.evaluate('() => _tolte'); atteso(tolte and await C.evaluate('() => _centro.length') == 1, f'letto subito: l\'avviso non si riesce a togliere {tolte}')

        # 1. lo stesso avviso due volte: il secondo è muto, il numero non cambia e ne resta uno. Un messaggio in più suona
        await tutto_letto(B); await T.chiudi(); ora = await T.Q.evaluate('() => Date.now()'); uno = {'f': ora - 3600000, 'm': [ora + 1000], 'n': 1, 'da': 'Carlo'}
        await T.consegna(uno); await T.consegna(uno); u = await ultimi(T, 2); atteso([x[2] for x in u] == [False, True] and u[0][:2] == u[1][:2] == ['Carlo ha scritto', '1 messaggio da leggere'] and await T.numero() == 1 and len(await T.avvisi()) == 1, f'lo stesso avviso due volte: {u} {await T.numero()} {await T.avvisi()}')
        due = dict(uno, m=[ora + 1000, ora + 5000], n=2); await T.consegna(due); u = await ultimi(T); atteso(u[0][2] is False, f'un messaggio in più suona: {u}'); await T.consegna(uno); atteso((await ultimi(T))[0][2] is True, 'una busta di prima arrivata in ritardo non risuona')
        # un invito: due volte muto, spostato suona ancora
        inv = dict(due, i=['x1'], o=[ora - 4000], e='nc'); await T.consegna(inv); await T.consegna(inv); sp = dict(inv, o=[ora - 1000], e='sc'); await T.consegna(sp); await T.consegna(sp); u = await ultimi(T, 4); atteso([x[2] for x in u] == [False, True, False, True] and [x[3] for x in u] == ['oggi', 'oggi', 'calendario', 'calendario'], f'invito, di nuovo, spostato, di nuovo: {u}')
        # già letto tutto: muto, e non dice che c'è un messaggio nuovo. Una busta che non si legge e le prove: suonano
        await T.consegna({'f': ora + 9000, 'm': [ora + 1000], 'n': 1, 'da': 'Carlo'}); u = await ultimi(T); atteso(u[0][:3] == ['Carlo ha scritto', 'già letto · 1 invito', True], f'già letto: {u}')
        await T.consegna('non è una busta'); atteso((await ultimi(T))[0][2] is False, f'busta illeggibile: {await ultimi(T)}')
        for _ in range(2): await T.consegna({'p': 1, 'da': 'Marco', 'm': [ora + 5000], 'n': 1, 'f': 0})
        u = await ultimi(T, 2); atteso([x[2] for x in u] == [False, False], f'le prove suonano sempre: {u}')
        # la prova non conta come un avviso già dato
        await T.consegna({'p': 1, 'da': 'Marco', 'm': [ora + 20000], 'n': 1, 'f': 0}); await T.consegna({'f': 0, 'm': [ora + 20000], 'n': 1, 'da': 'Carlo'}); atteso((await ultimi(T))[0][2] is False, 'un messaggio di cui aveva detto solo la prova suona'); await T.consegna({'f': 0, 'm': [ora + 20000], 'n': 1, 'da': 'Carlo'}); atteso((await ultimi(T))[0][2] is True, 'e la volta dopo no')
        # e non cambia quello che il telefono sapeva: che cosa c'è da leggere e a che punto erano i file degli altri
        await T.consegna({'f': 0, 'm': [ora + 21000], 'n': 1, 'da': 'Carlo', 'w': ['c', ora]}); prima = await T.stato(); await T.consegna({'p': 1, 'da': 'Marco'}); dopo = await T.stato(); atteso(prima.get('w') == [['c', ora]] and dopo == prima, f'la prova non cambia lo stato: {prima} {dopo}')
        # una memoria rovinata non zittisce
        await T.Q.evaluate("async k => (await caches.open('fm-campana')).put(k + 'campana-detti', new Response('{rotto'))", T.scope); await T.consegna({'f': 0, 'm': [ora + 20000], 'n': 1, 'da': 'Carlo'}); atteso((await ultimi(T))[0][2] is False, 'memoria rovinata: suona')
        # dopo mesi di avvisi la memoria non cresce: restano gli ultimi trecento, e quello appena dato c'è
        await T.Q.evaluate("async k => (await caches.open('fm-campana')).put(k + 'campana-detti', new Response(JSON.stringify([...Array(700)].map((_, i) => String(i + 1)))))", T.scope); await T.consegna({'f': 0, 'm': [ora + 22000], 'n': 1, 'da': 'Carlo'})
        memo = await T.Q.evaluate("async k => (await (await caches.open('fm-campana')).match(k + 'campana-detti')).json()", T.scope); atteso(len(memo) == 300 and str(ora + 22000) in memo and '1' not in memo, f'memoria degli avvisi dati: {len(memo)} {memo[-2:]}')
        # spento il campanello quel ricordo se ne va
        ric = "async k => { const r = await (await caches.open('fm-campana')).match(k + 'campana-detti'); return r ? (await r.text()).length : 0; }"; atteso(await T.Q.evaluate(ric, T.scope) > 0, 'gli avvisi già dati sono sul telefono'); await T.apri(); await B.evaluate("() => FM.campanello.spegni()"); await B.wait_for_timeout(300); atteso(await T.Q.evaluate(ric, T.scope) == 0, 'spento: via anche quelli'); await attiva(B); await allinea(B, R, C); await tutto_letto(R, B, C); await suonate()

        # 2. dove porta il tocco: un invito nuovo a Oggi, dove si legge e si risponde
        await allinea(C); cena = await C.evaluate(NUOVO, [4, '20:00', {'n': 'Cena dal calendario', 'per': 'tutti'}]); await C.wait_for_timeout(500); await T.chiudi(); await M.chiudi(); sb, sr = await suonate(T.Q, M.Q); await T.consegna(*sb); await M.consegna(*sr)
        await T.tocca(); await T.apri(); atteso(await finche(B, VEDE, 'Cena dal calendario', 4000) and await B.evaluate('() => pagina') == 'casa', f'toccato l\'invito: pagina {await B.evaluate("() => pagina")}')
        await M.tocca(); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(1300); await R.evaluate(TOGLI); atteso(await finche(R, VEDE, 'Cena dal calendario', 4000) and await R.evaluate('() => FM_TAB()') == 'oggi', f'Marco, toccato l\'invito: {await R.evaluate("() => FM_TAB()")}'); await altrove(R)
        # spostato: il Calendario dice quando, anche a chi aveva già risposto (e se lì era aperto un altro giorno, torna l'elenco)
        await tutto_letto(B); await allinea(C); await suonate(); await T.chiudi(); SPOSTA = "([k, g]) => { const d = new Date(Date.now() + g * 864e5), x = FM.mio().cene.find(x => x.id === k); FM.modificaEvento(k, Object.assign({}, x, { q: FM.iso(d) + 'T21:00' })); return FM.sync(); }"; await C.evaluate(SPOSTA, [cena, 6]); await C.wait_for_timeout(500); await T.consegna(*(await suonate(T.Q))[0])
        await T.tocca(); await T.apri(); atteso(await finche(B, VEDE, 'Cena dal calendario', 4000) and await B.evaluate('() => pagina') == 'calendario', f'toccato l\'avviso di un invito spostato: {await B.evaluate("() => pagina")}')
        await B.evaluate("() => { apri('calendario'); document.querySelector('[data-g].oggi').click(); }"); await B.wait_for_timeout(200); await altrove(B); await segna_tocco(T, ' calendario'); await B.evaluate(TORNA); atteso(await finche(B, VEDE, 'Cena dal calendario', 4000) and await B.evaluate('() => pagina') == 'calendario', f'con un altro giorno aperto: {await B.evaluate("() => pagina")}')
        # più lontano di due settimane Oggi non lo mostra in cima: anche lì il Calendario
        await tutto_letto(B, R); await allinea(C); await suonate(); await T.chiudi(); await M.chiudi(); await C.evaluate(NUOVO, [30, '20:00', {'n': 'Festa lontana', 'k': 'festa', 'per': 'tutti'}]); await C.wait_for_timeout(500); sb, sr = await suonate(T.Q, M.Q); await T.consegna(*sb); await M.consegna(*sr)
        for t, dove in ((T, '() => pagina'), (M, '() => FM_TAB()')):
            a = await t.avvisi(); await t.tocca(); await t.apri(); atteso(a == [['Carlo invita a una festa', 'Apri per rispondere']] and await finche(t.P, LEGGE, 'Festa lontana', 4000) and await t.P.evaluate(dove) == 'calendario', f'toccato un invito lontano: {a} {await t.P.evaluate(dove)}'); await altrove(t.P)
        # un messaggio: i Messaggi
        await tutto_letto(B); await T.chiudi(); await allinea(C); await manda(C, 'Un messaggio'); await C.wait_for_timeout(400); await T.consegna(*(await suonate(T.Q))[0]); await T.tocca(); await T.apri(); await B.wait_for_timeout(300); atteso(await B.evaluate('() => pagina') == 'messaggi', f'toccato un messaggio: {await B.evaluate("() => pagina")}')
        # l'iPhone può segnare il tocco quando l'app è già aperta da un po': vale lo stesso. Se intanto si è già toccato altro no
        await altrove(B); await T.chiudi(); await T.apri(); await B.wait_for_timeout(300); await segna_tocco(T); atteso(await finche(B, "() => pagina === 'messaggi'", None, 5000), 'tocco segnato dopo quasi due secondi'); await altrove(B)
        await T.chiudi(); await T.apri(); await B.mouse.click(200, 500); await segna_tocco(T, '', 2000); await B.wait_for_timeout(3800); atteso(await B.evaluate('() => pagina') != 'messaggi', 'chi sta già usando l\'app non viene spostato')
        # un tocco di un minuto e mezzo fa, rimasto lì senza che l'app lo leggesse: chi la apre adesso la apre per conto suo
        await T.chiudi(); await T.apri(); await segna_tocco(T, '', 90000); await B.wait_for_timeout(1600); atteso(await B.evaluate('() => pagina') != 'messaggi', 'un tocco vecchio non vale più')

        # 3. GitHub dà ancora la copia di un attimo prima: numero e avviso restano, e dopo qualche secondo arriva il messaggio
        await tutto_letto(B); await allinea(R, C, B); gid = await B.evaluate('() => FM.cfg().gist'); indietro = {'copia': None, 'lette': 0}
        async def forse(route):
            r = route.request
            if r.method == 'GET' and r.url.endswith('/gists/' + gid) and indietro['copia']:
                indietro['lette'] += 1; c = indietro['copia']; return await route.fulfill(status=200, headers={'Content-Type': 'application/json', 'ETag': 'W/"vecchia"', 'Access-Control-Expose-Headers': 'ETag'}, body=json.dumps({'id': gid, 'files': {k: {'content': v['content'], 'truncated': False} for k, v in c.items()}}))
            await route.fallback()
        await B.context.route('https://api.github.com/**', forse); await T.chiudi(); await suonate(); prima = copy.deepcopy(G[gid]); await manda(R, 'Chi prende il pane?'); await R.evaluate(NUOVO, [5, '20:00', {'n': 'Ancora una cena', 'per': 'tutti'}]); await R.wait_for_timeout(500); sb, = await suonate(T.Q); await T.consegna(*sb); n0 = await T.numero()
        indietro['copia'] = prima; await T.apri(); await finche(B, "() => window.FM && FM.stato.fase === 'ok'", None, 8000); await B.wait_for_timeout(400); na, av = await B.evaluate(NUMERO_APP), await T.avvisi(); atteso(n0 == 2 and na in (None, 2) and len(av) == 1 and indietro['lette'] >= 1, f'copia di prima: numero {n0} → {na}, avvisi {av}, letture {indietro["lette"]}')
        indietro['copia'] = None; atteso(await finche(B, "() => FM.nonLetti() === 1 && FM.invitiAperti().length === 1", None, 8000), 'e da sola, dopo qualche secondo, l\'app trova messaggio e invito'); await B.wait_for_timeout(300); atteso(await B.evaluate(NUMERO_APP) in (None, 2), f'il numero resta giusto: {await B.evaluate(NUMERO_APP)}')
        # con l'app ancora viva, ma messa via
        await tutto_letto(B); await allinea(R, B); dietro = "si => Object.defineProperty(WindowClient.prototype, 'visibilityState', { configurable: true, get: () => si ? 'hidden' : 'visible' })"; await T.W.evaluate(dietro, True); await B.evaluate(ESCE); await B.wait_for_timeout(300); await B.evaluate("() => { _pal.length = 0; }"); prima = copy.deepcopy(G[gid]); await manda(R, 'E il vino?'); await R.wait_for_timeout(400); sb, = await suonate(T.Q); indietro['copia'] = prima; await T.consegna(*sb); await B.wait_for_timeout(1000)
        atteso((await B.evaluate('() => _pal') or [1])[-1] == 1 and len(await T.avvisi()) == 1, f'app messa via: {await B.evaluate("() => _pal")} {await T.avvisi()}'); indietro['copia'] = None; await T.W.evaluate(dietro, False); await B.evaluate(RIENTRA)
        # annunciati e poi tolti da chi li aveva scritti: quella non è una copia vecchia, e aprendo l'app numero e avviso si correggono subito
        await tutto_letto(B); await allinea(R); await T.chiudi(); await manda(R, 'Sbagliato'); via = await R.evaluate(NUOVO, [7, '20:00', {'n': 'Cena sbagliata', 'per': 'tutti'}]); await R.wait_for_timeout(400); await T.consegna(*(await suonate(T.Q))[0]); n1 = await T.numero(); await R.evaluate("k => { const m = FM.mio(); m.cene = m.cene.filter(x => x.id !== k); m.via = (m.via || []).concat([k]); FM.eliminaMsg(FM.messaggi().slice(-1)[0].id); return FM.sync(); }", via); await T.apri(); await B.wait_for_timeout(300)
        atteso(n1 == 2 and await B.evaluate(NUMERO_APP) == 0 and await T.avvisi() == [], f'messaggio e invito tolti: numero {n1} → {await B.evaluate(NUMERO_APP)}, avvisi {await T.avvisi()}')
        # un file che non arriva mai (qui: chi manda dice di essere più avanti di quello che c'è) non tiene il numero fermo per sempre: dopo tre minuti vale lo spazio
        await T.chiudi(); ora = await T.Q.evaluate('() => Date.now()'); await T.consegna({'f': ora - 9000, 'm': [ora + 1000], 'n': 1, 'da': 'Marco', 'w': ['r', ora + 600000]}); await T.apri(); await B.wait_for_timeout(300); n1 = await B.evaluate(NUMERO_APP); await B.evaluate("() => { const o = Date.now.bind(Date); Date.now = () => o() + 185000; }"); await allinea(B); await B.wait_for_timeout(300)
        atteso(n1 in (None, 1) and await B.evaluate(NUMERO_APP) == 0 and await T.avvisi() == [], f'un file che non arriva: numero {n1} → {await B.evaluate(NUMERO_APP)}, avvisi {await T.avvisi()}')
        # risposto a un invito mentre il controllo non fa testo: non resta contato
        await T.chiudi(); await suonate(); altro = await R.evaluate(NUOVO, [8, '20:00', {'n': 'Un\'altra cena', 'per': 'tutti'}]); await R.wait_for_timeout(400); sb, = await suonate(T.Q); sb[-1]['w'][1] += 600000; await T.consegna(sb[-1]); n1 = await T.numero(); await T.apri(); await B.evaluate("k => { FM.rispondiCena(k, 'si'); return FM.sync(); }", altro); await B.wait_for_timeout(300)
        atteso(n1 == 1 and await B.evaluate(NUMERO_APP) == 0, f'risposto nel dubbio: numero {n1} → {await B.evaluate(NUMERO_APP)} {await T.stato()}')

        # 4. sull'iPhone il service worker può non trovare l'app anche se è aperta: se ne accorge lei, guardando sul telefono ogni dieci secondi. E un tocco sull'avviso vale anche così
        await tutto_letto(C); await K.W.evaluate("() => { clients.matchAll = async () => []; clients.openWindow = async () => null; }"); await suonate(); await manda(R, 'App aperta'); await R.wait_for_timeout(400); await K.consegna(*(await suonate(C))[0]); t4 = time.monotonic()
        atteso(await C.evaluate("() => FM.nonLetti()") == 0 and await finche(C, "() => FM.nonLetti() === 1", None, 12500), f'busta trovata dall\'app da sola in {round(time.monotonic() - t4, 1)} s'); await K.tocca(); atteso(await finche(C, "() => pagina === 'messaggi'", None, 11000), 'e il tocco porta ai Messaggi')

        # 0. (seguito) passati i trenta secondi
        while time.monotonic() - t0 < 33: await C.wait_for_timeout(500)
        tolte = await C.evaluate('() => _tolte'); atteso(await C.evaluate('() => _centro.length') == 0 and sum(x > 29000 for x in tolte) == 1, f'passati i trenta secondi l\'app lo toglie da sola, e una volta basta: {tolte}')
        print('errori', eR, eB, eC, round(time.monotonic() - t0), 's'); await b.close()
asyncio.run(main())
