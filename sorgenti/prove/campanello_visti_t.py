"""Campanello · quello che il telefono sa già (2/1/2027). Avvisi veri del browser.
- un invito a cui si era risposto e che poi viene spostato torna da vedere: numero e avviso restano, anche aprendo l'app senza rete o con la copia di prima di GitHub, finché l'app non ha visto il cambio;
- di un invito che l'app conosce e che cambia si dice anche quando l'avviso parte per altro, e nel numero conta una volta sola;
- una busta in ritardo su un invito a cui si è già risposto non suona, non conta e non resta;
- il doppione di un messaggio già letto non porta via l'avviso di un invito non ancora visto;
- la memoria del telefono può rispondere tardi: il numero non si sbaglia e quello che si sapeva non si perde;
- messa via l'app prima che si accorga della busta, il numero resta quello della busta;
- in una busta stanno dieci inviti e il telefono ne ricorda sessanta; il testo di una chiamata è sempre la sua frase."""
import os, copy, time
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
NUOVO = "async ([g, o, altro]) => { const d = new Date(Date.now() + g * 864e5), e = FM.nuovoEvento(Object.assign({ k: 'cena', q: FM.iso(d) + 'T' + o }, altro)); await FM.sync(); return e.id; }"
CAMBIA = "([k, g, altro]) => { const d = new Date(Date.now() + g * 864e5), x = FM.mio().cene.find(x => x.id === k); FM.modificaEvento(k, Object.assign({}, x, { q: FM.iso(d) + 'T21:00' }, altro)); return FM.sync(); }"
SI = "k => { FM.rispondiCena(k, 'si'); return FM.sync(); }"
QUANDO = "k => { const x = FM.mio().cene.find(x => x.id === k); return Math.floor(x.m || x.t); }"
NUMERO_APP = "() => window._pal.length ? window._pal[window._pal.length - 1] : null" # il numero messo dall'app da quando è aperta (T.numero() è quello messo ad app chiusa); None: non l'ha toccato
MOSTRATI = "n => _mostrati.slice(-n)"
LENTA = "ms => { const m = self._match = self._match || Cache.prototype.match; let una = 1; Cache.prototype.match = async function (k) { if (ms && una && String(k.url || k).includes('campana-stato')) { una = 0; await new Promise(ok => setTimeout(ok, ms)); } return m.apply(this, arguments); }; }"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium'); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await schermo(P, 402, 874, 62, 34); await altrove(P)
        await collega(b, R); await allinea(B, C)
        for P in (B, C, R): await attiva(P)
        await allinea(R, B, C, R); T = await Telefono().prepara(B, 'family/b/'); M = await Telefono().prepara(R, 'muoviti/'); await suonate()
        gid = await B.evaluate('() => FM.cfg().gist'); rete = {'giù': False, 'copia': None}
        async def forse(route):
            """GitHub dal telefono di B e di Marco: come sempre, senza rete, oppure con la copia di un attimo prima"""
            r = route.request
            if rete['giù']: return await route.abort('internetdisconnected')
            if r.method == 'GET' and r.url.endswith('/gists/' + gid) and rete['copia']:
                return await route.fulfill(status=200, headers={'Content-Type': 'application/json', 'ETag': 'W/"vecchia"', 'Access-Control-Expose-Headers': 'ETag'}, body=json.dumps({'id': gid, 'files': {k: {'content': v['content'], 'truncated': False} for k, v in rete['copia'].items()}}))
            await route.fallback()
        for P in (B, R): await P.context.route('https://api.github.com/**', forse)
        spostata = [['Carlo ha spostato una cena', 'Apri per vedere quando']]

        # 1. C mette una cena, B e Marco rispondono «ci sono», poi C la sposta. Aperta senza rete l'app non sa ancora niente: numero e avviso restano, tutte le volte
        cena = await C.evaluate(NUOVO, [4, '20:00', {'n': 'Cena alfa', 'per': 'tutti'}]); await allinea(B, R)
        for P in (B, R): await P.evaluate(SI, cena)
        await allinea(C, B, R); await suonate(); await T.chiudi(); await M.chiudi(); await C.evaluate(CAMBIA, [cena, 6, {}]); await C.wait_for_timeout(500); sb, sr = await suonate(T.Q, M.Q); await T.consegna(*sb); await M.consegna(*sr)
        atteso(await T.avvisi() == spostata and await T.numero() == 1 and await M.avvisi() == spostata and not await M.numero(), f'spostata dopo la risposta: {await T.avvisi()} {await T.numero()} {await M.avvisi()} {await M.numero()}'); rete['giù'] = True
        for volta in ('la prima', 'la seconda'):
            await T.apri(); await B.wait_for_timeout(700); n = await B.evaluate(NUMERO_APP); atteso(n in (None, 1) and await T.avvisi() == spostata, f'aperta senza rete, {volta} volta: numero {n}, avvisi {await T.avvisi()}'); await T.chiudi()
        await M.apri(); await R.wait_for_timeout(700); n = await R.evaluate(NUMERO_APP); atteso(n in (None, 0) and await M.avvisi() == spostata, f'Marco, aperta senza rete: numero {n}, avvisi {await M.avvisi()}')
        # torna la rete: l'app ha visto il cambio. Il numero resta (l'invito è da guardare), l'avviso se ne va; con la risposta nuova il numero scende
        rete['giù'] = False; await T.apri(); await allinea(B, R); await B.wait_for_timeout(400); atteso(await B.evaluate(NUMERO_APP) == 1 and await T.avvisi() == [] and await M.avvisi() == [], f'con la rete: numero {await B.evaluate(NUMERO_APP)}, avvisi {await T.avvisi()} {await M.avvisi()}')
        for P in (B, R): await P.evaluate(SI, cena)
        await B.wait_for_timeout(300); atteso(await B.evaluate(NUMERO_APP) == 0, f'risposto di nuovo: {await B.evaluate(NUMERO_APP)}'); await allinea(C, B, R)

        # 2. lo stesso se GitHub dà ancora la copia di prima
        await suonate(); await T.chiudi(); prima = copy.deepcopy(G[gid]); await C.evaluate(CAMBIA, [cena, 7, {}]); await C.wait_for_timeout(500); await T.consegna(*(await suonate(T.Q))[0]); rete['copia'] = prima
        await T.apri(); await finche(B, "() => window.FM && FM.stato.fase === 'ok'", None, 8000); await B.wait_for_timeout(400); n = await B.evaluate(NUMERO_APP); atteso(n in (None, 1) and await T.avvisi() == spostata, f'copia di prima: numero {n}, avvisi {await T.avvisi()}')
        # risposto intanto, sotto il giorno di prima: vale per quello. Numero e avviso restano, e saputo del cambio si chiede di nuovo
        await B.evaluate("k => { FM.rispondiCena(k, 'si'); }", cena); await B.wait_for_timeout(600); n = await B.evaluate(NUMERO_APP); atteso(n in (None, 1) and await T.avvisi() == spostata, f'risposto con la copia di prima: numero {n}, avvisi {await T.avvisi()} {await T.stato()}'); rete['copia'] = None
        await allinea(B, B); await B.wait_for_timeout(300); atteso(await B.evaluate(NUMERO_APP) == 1 and await T.avvisi() == [] and await B.evaluate("() => FM.invitiAperti().map(x => x.id)") == [cena], f'saputo del cambio: {await B.evaluate(NUMERO_APP)} {await T.avvisi()} {await B.evaluate("() => FM.invitiAperti().length")}')
        await B.evaluate(SI, cena); await B.wait_for_timeout(300); atteso(await B.evaluate(NUMERO_APP) == 0, f'risposto sotto il giorno giusto: {await B.evaluate(NUMERO_APP)}'); await allinea(C, B)

        # 3. un invito che l'app conosce e a cui non si è ancora risposto viene spostato: l'avviso lo dice, anche se aprendo l'app manca la rete. Poi scrive Marco: l'avviso è il suo, e dice anche dell'invito. Nel numero conta una volta
        due = await C.evaluate(NUOVO, [5, '20:00', {'n': 'Cena beta', 'per': 'tutti'}]); await allinea(B, R); await B.wait_for_timeout(300); atteso(await B.evaluate(NUMERO_APP) == 1, f'un invito da vedere: {await B.evaluate(NUMERO_APP)}'); await suonate(); await T.chiudi()
        await C.evaluate(CAMBIA, [due, 8, {}]); await C.wait_for_timeout(500); await T.consegna(*(await suonate(T.Q))[0]); atteso(await T.avvisi() == spostata and await T.numero() == 1, f'invito senza risposta, spostato: {await T.avvisi()} {await T.numero()}')
        rete['giù'] = True; await T.apri(); await B.wait_for_timeout(500); n = await B.evaluate(NUMERO_APP); atteso(n in (None, 1) and await T.avvisi() == spostata, f'aperta senza rete: numero {n}, avvisi {await T.avvisi()}'); await T.chiudi(); rete['giù'] = False
        await allinea(R); await suonate(); await manda(R, 'Io ci sono'); await R.wait_for_timeout(500); await T.consegna(*(await suonate(T.Q))[0]); atteso(await T.avvisi() == [['Marco ha scritto', '1 messaggio da leggere · 1 invito']] and await T.numero() == 2, f'poi un messaggio: {await T.avvisi()} {await T.numero()} {await T.stato()}')

        # 4. una busta in ritardo: parla di un invito a cui qui si è già risposto
        await T.apri(); await allinea(B); await chat(B); await finche(B, "() => FM.nonLetti() === 0"); await altrove(B); v = await C.evaluate(QUANDO, due); await B.evaluate(SI, due); await B.wait_for_timeout(400); await T.chiudi(); ora = await T.Q.evaluate('() => Date.now()')
        for e, t in (('nc', 'Carlo invita a una cena'), ('sc', 'Carlo ha spostato una cena')):
            await T.consegna({'f': ora, 'm': [], 'n': 0, 'da': 'Carlo', 'e': e, 'i': [due], 'o': [v], 'w': ['c', ora - 60000]}); u = (await T.W.evaluate(MOSTRATI, 1))[0]; atteso(u[:3] == [t, 'Hai già risposto', True] and await T.avvisi() == [] and await T.numero() == 0, f'in ritardo ({e}): {u} {await T.avvisi()} {await T.numero()}')
        # spostato dopo la risposta: quello sì
        await T.consegna({'f': ora, 'm': [], 'n': 0, 'da': 'Carlo', 'e': 'sc', 'i': [due], 'o': [ora + 1000], 'w': ['c', ora - 60000]}); u = (await T.W.evaluate(MOSTRATI, 1))[0]; atteso(u[:3] == spostata[0] + [False] and await T.numero() == 1, f'spostato dopo la risposta: {u} {await T.numero()}')

        # 5. il doppione di un messaggio già letto, con un invito annunciato e non ancora visto: resta un avviso che dice dell'invito
        await T.apri(); await allinea(R, B); await manda(R, 'Ciao'); await R.wait_for_timeout(400); sb, = await suonate(B); await allinea(B); await chat(B); await finche(B, "() => FM.nonLetti() === 0"); await altrove(B); await allinea(B); await B.wait_for_timeout(300); await T.chiudi()
        await allinea(C); await suonate(); tre = await C.evaluate(NUOVO, [9, '20:00', {'n': 'Cena gamma', 'per': 'tutti'}]); await C.wait_for_timeout(500); await T.consegna(*(await suonate(T.Q))[0]); await T.consegna(sb[-1]); a, u = await T.avvisi(), (await T.W.evaluate(MOSTRATI, 1))[0]
        atteso(len(a) == 1 and '1 invito' in a[0][1] and u[2] is True and u[3] == 'oggi' and await T.numero() == 1, f'invito, poi il doppione di un messaggio letto: {a} {u} {await T.numero()}')

        # 6. la memoria del telefono risponde dopo più di un secondo: si aspetta, il numero è giusto e quello che si sapeva resta
        await T.apri(); await allinea(B); await B.wait_for_timeout(300); atteso(await B.evaluate(NUMERO_APP) == 1, 'un invito conosciuto'); await T.chiudi(); s0 = await T.stato(); await T.W.evaluate(LENTA, 1300); ora = await T.Q.evaluate('() => Date.now()'); uno = {'f': s0['f'], 'm': [ora], 'n': 1, 'da': 'Carlo'}
        await T.consegna(uno); s1 = await T.stato(); atteso(await T.numero() == 2 and s1['i'] == s0['i'] and s1['x'] == 1 and len(await T.avvisi()) == 1, f'memoria lenta (1,3 s): {await T.numero()} {s1}')
        # o non risponde affatto: l'avviso arriva lo stesso e suona; il numero non scende a zero, la memoria non si riscrive a metà, e alla busta dopo tutto torna
        await T.W.evaluate(LENTA, 9000); await T.consegna(dict(uno, m=[ora, ora + 1000], n=2)); u = (await T.W.evaluate(MOSTRATI, 1))[0]; await T.Q.wait_for_timeout(300); s2 = await T.stato(); atteso(u[:3] == ['Carlo ha scritto', '2 messaggi da leggere', False] and s2 == s1 and await T.numero() >= 2, f'memoria ferma: {u} {await T.numero()} {s2 == s1} {s2}')
        await T.W.evaluate("() => { self._pal.length = 0; }"); await T.W.evaluate(LENTA, 9000); await T.consegna({'p': 1, 'da': 'Marco'}); await T.Q.wait_for_timeout(300); atteso(0 not in await T.W.evaluate('_pal'), f'memoria ferma, niente da contare: il numero non si cancella {await T.W.evaluate("_pal")}')
        await T.W.evaluate(LENTA, 0); await T.consegna(dict(uno, m=[ora, ora + 1000, ora + 2000], n=3)); atteso(await T.numero() == 4, f'alla busta dopo: tre messaggi e un invito, {await T.numero()}')

        # 7. l'iPhone non dice all'app che è arrivata una busta, e la si mette via prima che se ne accorga da sé (ogni dieci secondi): il numero resta quello della busta
        await T.apri(); await allinea(B, R); await chat(B); await finche(B, "() => FM.nonLetti() === 0"); await altrove(B); await allinea(B); await B.evaluate("() => { FM.invitiAperti().forEach(x => FM.rispondiCena(x.id, 'si')); return FM.sync(); }"); await B.wait_for_timeout(300)
        await T.W.evaluate("() => { self._cerca = clients.matchAll; clients.matchAll = async () => []; }"); await suonate(); await manda(R, 'Arrivo'); await R.wait_for_timeout(400); sb, = await suonate(B); await B.evaluate("() => { FM.orologio('campana'); _pal.length = 0; }"); await T.consegna(*sb); await B.evaluate(ESCE); await B.wait_for_timeout(900)
        n = await B.evaluate(NUMERO_APP); atteso(await T.numero() == 1 and n in (None, 1) and len(await T.avvisi()) == 1, f'messa via subito: numero {await T.numero()} → {n}, avvisi {await T.avvisi()}')
        await T.W.evaluate("() => { clients.matchAll = self._cerca; }"); await B.evaluate(RIENTRA); await B.wait_for_timeout(400); atteso(await B.evaluate(NUMERO_APP) == 1, f'tornata davanti: {await B.evaluate("() => _pal")}'); await chat(B); atteso(await finche(B, "() => _pal[_pal.length - 1] === 0", None, 4000), f'e letta va a zero: {await B.evaluate("() => _pal")}'); await altrove(B)

        # 8. in una busta stanno dieci inviti (prima quello di cui parla, poi i più vicini), e il telefono ne ricorda sessanta
        await allinea(C, B); ids = await C.evaluate("async () => { const l = []; for (let i = 0; i < 64; i++) { const d = new Date(Date.now() + (i + 1) * 864e5); l.push(FM.nuovoEvento({ k: 'cena', q: FM.iso(d) + 'T19:00', n: 'N' + i }).id); } await FM.sync(); return l; }"); await C.wait_for_timeout(900); sb, = await suonate(B)
        ultima = sb[-1]; atteso(len(ultima['i']) == 10 and len(ultima['o']) == 10 and ultima['i'][0] in ids, f'dieci inviti in una busta: {len(ultima["i"])} {len(ultima["o"])}'); await allinea(B); await B.wait_for_timeout(600); s = await T.stato(); atteso(len(s['i']) == 60 and len(s['g']) == 60 and await B.evaluate(NUMERO_APP) == await B.evaluate('() => FM.invitiAperti().length'), f'sessanta ricordati: {len(s["i"])} {len(s.get("g", []))} {await B.evaluate(NUMERO_APP)}')

        # 9. il testo di una chiamata è sempre la sua frase, anche se nel file ce n'è un altro: la chat e l'avviso dicono la stessa cosa
        await C.evaluate("() => { FM.chiamaTutti(2); const m = FM.mio().msgs.slice(-1)[0]; m.x = 'Un testo scritto a mano'; return FM.sync(); }"); await allinea(B); atteso(await B.evaluate("() => FM.messaggi().slice(-1)[0].x") == 'Sono qui sotto, scendete', f'testo della chiamata: {await B.evaluate("() => FM.messaggi().slice(-1)[0].x")}')
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
