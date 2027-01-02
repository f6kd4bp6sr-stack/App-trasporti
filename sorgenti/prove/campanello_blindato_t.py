"""Campanello · blindato (1/1/2027, chiesto da Marco: «Blinda funzione e rendi prioritaria funzionalità»). Quello che può andare storto per strada non deve far perdere un avviso:
- di quello che un telefono spento o senza rete non ha ancora ricevuto Apple tiene una busta sola, l'ultima: perciò ogni busta dice tutto quello che aspetta (messaggi, chiamata, inviti), anche la prova di Regia;
- un invito suona finché è nel futuro, anche se era un altro appuntamento messo da tempo, o se è rimasto fermo giorni sul telefono senza rete;
- il campanello viene prima del resto: il messaggio parte subito, la richiesta va in rete per prima, e se il servizio non risponde si riprova dopo tre secondi, appena torna la rete e quando si mette via l'app.
Gli avvisi qui sono quelli veri del browser."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
ULTIMO = "() => window._pal.length ? window._pal[window._pal.length - 1] : null"
NUOVO = "async ([g, o, altro]) => { const d = new Date(Date.now() + g * 864e5), e = FM.nuovoEvento(Object.assign({ k: 'cena', q: FM.iso(d) + 'T' + o }, altro)); await FM.sync(); return e.id; }"
# quando parte ogni richiesta (in millesimi, dall'apertura della pagina), verso chi e come
TEMPI = """() => { if (window._tempi) return; window._tempi = []; const f = window.fetch; window.fetch = function (u, o) { o = o || {}; _tempi.push({ t: performance.now(), m: o.method || 'GET', u: String(u), k: !!o.keepalive, p: o.priority || '' }); const r = f.apply(this, arguments); r.then(() => { _tempi.fine = performance.now(); }, () => {}); return r; }; }"""
GITHUB, SERV = "x => /api\\.github/.test(x.u)", "x => /workers\\.dev/.test(x.u)"
async def arriva(T, ms=8000):
    """aspetta che al telefono arrivi una busta, senza che nessuno chieda niente all'app di chi scrive"""
    for _ in range(ms // 200):
        v, = await suonate(T)
        if v: return v
        await T.wait_for_timeout(200)
    return []
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium'); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await altrove(P)
        await collega(b, R); await allinea(B, C); await attiva(R); await attiva(B); await attiva(C); await allinea(R, B, C, R); T = await Telefono().prepara(B, 'family/b/'); M = await Telefono().prepara(R, 'muoviti/')

        # 1. il telefono di Bice è spento. Carlo invita a cena, poi Marco scrive: di due buste Apple tiene l'ultima. Deve bastare quella: dice del messaggio e dell'invito, e il numero li conta tutti e due
        vecchia = await C.evaluate(NUOVO, [2, '13:00', {}]); await allinea(B); await B.evaluate("id => { FM.rispondiCena(id, 'si'); return FM.sync(); }", vecchia); await allinea(R, C); await T.chiudi(); await suonate()
        cena = await C.evaluate(NUOVO, [3, '20:00', {}]); await C.wait_for_timeout(500); persa, = await suonate(T.Q); atteso(len(persa) == 1 and persa[0].get('e') == 'nc', f'la busta dell\'invito, che si perde: {persa}')
        await allinea(R); await manda(R, 'Che si mangia?'); await R.wait_for_timeout(500); sb, = await suonate(T.Q)
        atteso(len(sb) == 1 and 'e' not in sb[0] and sb[0].get('i') == [cena] and sb[0]['n'] == 1, f'la busta di Marco porta con sé anche l\'invito che aspetta una risposta (non quello a cui Bice ha già risposto): {sb}')
        await T.consegna(*sb); atteso(await T.avvisi() == [['Marco ha scritto', '1 messaggio da leggere · 1 invito']] and await T.numero() == 2, f'l\'invito non si perde: {await T.avvisi()} {await T.numero()}')
        # aperta l'app l'invito è visto: gli avvisi dopo non lo ripetono, il numero continua a contarlo finché aspetta una risposta
        await T.apri(); await allinea(B); await chat(B); atteso(await finche(B, "() => FM.nonLetti() === 0"), 'letto'); await altrove(B); await B.wait_for_timeout(300); await T.chiudi(); await suonate(); await manda(R, 'Allora?'); await R.wait_for_timeout(500); sb, = await suonate(T.Q)
        await T.consegna(*sb); atteso(await T.avvisi() == [['Marco ha scritto', '1 messaggio da leggere']] and await T.numero() == 2, f'un invito già visto nell\'app non si annuncia di nuovo: {await T.avvisi()} {await T.numero()}')

        # 2. lo stesso per la «Prova» di Regia, che prende il posto delle altre: dice che è una prova e quello che aspetta. E non copre l'avviso vero, se c'è
        await T.apri(); await allinea(B); await chat(B); atteso(await finche(B, "() => FM.nonLetti() === 0"), 'letto'); await altrove(B); await B.wait_for_timeout(300); await T.chiudi()
        festa = await C.evaluate(NUOVO, [4, '17:00', {'k': 'festa'}]); await manda(C, 'Venite?'); await C.wait_for_timeout(500); await allinea(R); await suonate()
        atteso(await R.evaluate("() => FM.campanello.prova('b').then(() => 'ok', e => e.message)") == 'ok', 'prova mandata'); sb, = await suonate(T.Q); atteso(len(sb) == 1 and sb[0].get('p') == 1 and sb[0].get('n') == 1 and sorted(sb[0].get('i', [])) == sorted([cena, festa]), f'la prova porta con sé quello che aspetta: {sb}')
        await T.consegna(*sb); atteso(await T.avvisi() == [['🔔 Il campanello funziona', 'È solo una prova di Marco · 1 messaggio da leggere · 1 invito']] and await T.numero() == 3, f'e lo dice: {await T.avvisi()} {await T.numero()}')
        await manda(C, 'Dai!'); await C.wait_for_timeout(500); vero, = await suonate(T.Q); await T.consegna(*vero); uno = await T.avvisi(); atteso([x[0] for x in uno] == ['Carlo ha scritto'], f'un messaggio vero prende il posto della prova: {uno}')
        await T.consegna(*sb); await T.consegna(*sb); due = sorted(x[0] for x in await T.avvisi()); atteso(due == ['Carlo ha scritto', '🔔 Il campanello funziona'], f'la prova invece non toglie l\'avviso vero, e di prove ne resta una: {due}')

        # 3. nell'app di Marco il numero non conta gli inviti, ma l'avviso li dice lo stesso
        await T.apri(); await allinea(B); await allinea(R); await chat(R); atteso(await finche(R, "() => FM.nonLetti() === 0"), 'letto'); await altrove(R); await R.wait_for_timeout(400); await M.chiudi(); cena2 = await C.evaluate(NUOVO, [5, '20:00', {}]); await C.wait_for_timeout(500); await suonate()
        await allinea(B); await manda(B, 'Chi cucina?'); await B.wait_for_timeout(500); sm, = await suonate(M.Q); atteso(len(sm) == 1 and cena2 in sm[0].get('i', []), f'busta per Marco: {sm}')
        await M.consegna(*sm); atteso(await M.avvisi() == [['Bice ha scritto', '1 messaggio da leggere · 1 invito']] and await M.numero() == 1, f'app di Marco: {await M.avvisi()} {await M.numero()}')
        await M.apri(); await allinea(R, B, C); await R.evaluate("() => { FM.invitiAperti().forEach(x => FM.rispondiCena(x.id, 'si')); return FM.sync(); }"); await altrove(R)

        # 4. un invito suona finché è nel futuro: un impegno messo da giorni che diventa una cena; uno messo senza rete e partito due giorni dopo
        await T.chiudi(); await allinea(C); await suonate(); imp = await C.evaluate(NUOVO, [6, '20:00', {'k': 'impegno'}]); await C.evaluate("id => { FM.mio().cene.find(x => x.id === id).t -= 3 * 864e5; FM.profilo({}); return FM.sync(); }", imp); await C.wait_for_timeout(300); atteso(await suonate(T.Q) == [[]], 'un impegno non suona')
        await C.evaluate("id => { const v = FM.eventi().find(x => x.id === id); FM.modificaEvento(id, { k: 'cena', q: v.q, per: 'tutti' }); return FM.sync(); }", imp); await C.wait_for_timeout(500); sb, = await suonate(T.Q); atteso(len(sb) == 1 and sb[0].get('e') == 'nc' and sb[0]['i'][0] == imp, f'un impegno di tre giorni fa diventato una cena: {sb}')
        await stacca(C); tardi = await C.evaluate("([g, o]) => { const d = new Date(Date.now() + g * 864e5), e = FM.nuovoEvento({ k: 'festa', q: FM.iso(d) + 'T' + o }); e.t -= 2 * 864e5; const a = JSON.parse(localStorage['fm-c-attesa']); a['e:' + e.id] -= 2 * 864e5; localStorage['fm-c-attesa'] = JSON.stringify(a); FM.profilo({}); return e.id; }", [7, '17:00'])
        await C.wait_for_timeout(900); atteso(await suonate(T.Q) == [[]], 'senza rete non suona'); await riattacca(C); await C.evaluate("() => FM.sync()"); await C.wait_for_timeout(500); sb, = await suonate(T.Q); atteso(len(sb) == 1 and sb[0].get('e') == 'nf' and sb[0]['i'][0] == tardi, f'un invito rimasto due giorni senza rete, appena parte: {sb}')

        # 5. viene prima del resto: il messaggio parte subito, anche quello scritto mentre un altro controllo è in corso; e la richiesta al servizio passa davanti alle altre e va avanti anche se l'app si chiude
        await C.evaluate(TEMPI); await C.wait_for_timeout(1500); await C.evaluate("() => { _tempi.length = 0; window._t0 = performance.now(); FM.invia('Subito'); }"); await C.wait_for_timeout(1500); V = await C.evaluate("() => _tempi.map(x => ({ ...x, t: x.t - _t0 }))")
        g, s = [x for x in V if 'api.github' in x['u']], [x for x in V if 'workers.dev' in x['u']]; atteso(g and g[0]['t'] < 300, f'il messaggio parte subito, non dopo sei decimi: {g and round(g[0]["t"])} ms'); atteso(len(s) == 2 and all(x['p'] == 'high' and x['k'] is True for x in s), f'le chiamate al servizio, una per telefono, vanno per prime e non si fermano se l\'app si chiude: {s}')
        async def lenta(r): await asyncio.sleep(0.6 if r.request.method == 'PATCH' else 0); await r.fallback()
        await C.route('https://api.github.com/**', lenta); await C.evaluate("() => { _tempi.length = 0; FM.invia('Uno'); setTimeout(() => FM.invia('Due'), 350); }"); await C.wait_for_timeout(2600); await C.unroute('https://api.github.com/**'); V = await C.evaluate("() => _tempi.map(x => [x.m, Math.round(x.t), /workers/.test(x.u)])")
        p = [x for x in V if x[0] == 'PATCH']; dopo = [x for x in V if x[0] == 'GET' and p and x[1] > p[0][1]]; atteso(len(p) == 2 and dopo and dopo[0][1] - p[0][1] < 950, f'quello scritto durante un invio parte appena l\'invio è finito (600 ms di rete, non 1200): {V}')
        # dopo l'invio c'è da togliere l'invito con cui ci si è collegati (un'altra richiesta a GitHub, qui lenta due secondi): il campanello non la aspetta
        async def pulizia(r):
            if r.request.method == 'PATCH' and None in json.loads(r.request.post_data)['files'].values(): await asyncio.sleep(2)
            await r.fallback()
        await C.route('https://api.github.com/**', pulizia); await C.evaluate("() => { localStorage['fm-c-invito'] = JSON.stringify(FM.cfg().gist); _tempi.length = 0; window._t0 = performance.now(); FM.invia('Prima il campanello'); }"); await C.wait_for_timeout(1500)
        V = await C.evaluate("() => _tempi.map(x => [x.m, Math.round(x.t - _t0), /workers/.test(x.u)])"); atteso(any(x[2] for x in V) and len([x for x in V if x[0] == 'PATCH']) == 2, f'il campanello suona senza aspettare le altre richieste: {V}'); await C.wait_for_timeout(1300); await C.unroute('https://api.github.com/**')
        # una risposta a un invito, che non suona, aspetta come sempre: i tocchi vicini partono insieme
        await C.evaluate("() => { _tempi.length = 0; window._t0 = performance.now(); FM.profilo({}); FM.reagisci(FM.messaggi().filter(m => m.da === 'r').pop().id, '❤️'); }"); await C.wait_for_timeout(1300); g = await C.evaluate("() => _tempi.filter(x => /api\\.github/.test(x.u)).map(x => Math.round(x.t - _t0))"); atteso(g and g[0] > 450, f'quello che non suona aspetta ancora i suoi sei decimi: {g}')

        # 6. il servizio non risponde un attimo: si riprova da soli dopo tre secondi, senza aspettare il controllo del minuto dopo. Una volta sola
        await allinea(C); await suonate(); CF['giù'] = True; n0 = len(CF['viste']); await manda(C, 'Pronto?'); atteso(await finche(C, "() => Object.keys(JSON.parse(localStorage['fm-c-suona'])).length === 1", None, 3000) and len(CF['viste']) > n0, 'il servizio non risponde: resta da suonare'); CF['giù'] = False
        v = await arriva(T.Q, 7000); atteso(len(v) == 1 and v[0]['da'] == 'Carlo', f'riprovato da solo: {v}'); await C.wait_for_timeout(3500); atteso(await suonate(T.Q) == [[]], 'e non suona due volte')
        # non risponde nemmeno la seconda volta: riprova appena torna la rete, o quando si mette via l'app
        for cosa, fai in (('torna la rete', "() => dispatchEvent(new Event('online'))"), ('si mette via l\'app', ESCE)):
            # la seconda volta, non sapendo com'è andata la prima, chiede solo «ci sei?», una volta per tutti: niente risposta, niente buste
            CF['giù'] = True; n0 = len(CF['viste']); await manda(C, 'Ci sei? ' + cosa)
            for _ in range(40):
                if len(CF['viste']) >= n0 + 3: break
                await C.wait_for_timeout(200)
            await C.wait_for_timeout(300); CF['giù'] = False; await C.evaluate("() => FM.sync()"); await C.wait_for_timeout(700); q = [len(json.loads(x['corpo'])['b']) for x in CF['viste'][n0:]]; atteso(q == [1, 1, 0] and await suonate(T.Q) == [[]], f'{cosa}: dopo due volte aspetta un minuto: {q}')
            await C.evaluate(fai); v = await arriva(T.Q, 3000); atteso(len(v) == 1, f'{cosa}: suona subito: {len(v)}')
        await C.evaluate("() => { delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); }")

        # 7. un nome con le faccine non si taglia a metà di una faccina, né sul telefono di chi scrive né su quello di chi riceve
        ora = await T.Q.evaluate("() => Date.now()")
        for da, titolo in (('Anna' + ' ' * 3 + 'x' * 24 + '👍👍', None), ('🎂' * 40, None), ('Anna\ud83d', None)):
            await T.consegna(json.dumps({'f': ora, 'm': [ora + 5], 'n': 1, 'da': da})); t = (await T.avvisi())[0][0]; rotta = await T.Q.evaluate("t => /\\p{Cs}/u.test(t) || t.includes('\\uFFFD')", t); atteso(t.endswith(' ha scritto') and not rotta and len(t) <= 45, f'faccina intera: {t!r}')
        await C.evaluate("() => { FM.profilo({ nome: 'Carlo ' + 'x'.repeat(23) + '👍👍' }); return FM.sync(); }"); await allinea(R); await suonate(); await manda(C, 'Firmato'); await C.wait_for_timeout(500); sb, = await suonate(T.Q); atteso(len(sb) == 1 and not await T.Q.evaluate("t => /\\p{Cs}/u.test(t)", sb[0]['da']), f'nella busta: {sb and sb[0]["da"]!r}')
        await C.evaluate("() => { FM.profilo({ nome: 'Carlo' }); return FM.sync(); }"); await allinea(R)

        # 8. «Prova» su una persona la cui iscrizione è rovinata: lo dice con parole chiare, non con un errore del browser
        await C.evaluate("() => { const P = FM.mio().push, k = Object.keys(P).find(x => P[x].e); window._buona = P[k].p; P[k].p = 'B' + 'x'.repeat(86); FM.profilo({}); return FM.sync(); }"); await allinea(R); e = await R.evaluate("() => FM.campanello.prova('c').then(() => 'ok', e => e.message)")
        atteso('Carlo' in e and 'riattiv' in e and not re.search(r'operation|requirements|DataError|curve', e, re.I), f'iscrizione rovinata: {e!r}')

        # 9. l'app si chiude proprio mentre prepara le buste (cifrare prende un attimo): l'avviso non si perde, parte alla riapertura. _ferma: la cifratura aspetta finché non la si lascia andare
        FERMA = "() => { const s = crypto.subtle, g = s.generateKey.bind(s); window._ferma = []; s.generateKey = (...a) => window._ferma ? new Promise(r => _ferma.push(() => r(g(...a)))) : g(...a); }"
        LASCIA = "() => { const l = _ferma; window._ferma = null; l.forEach(f => f()); }"
        await allinea(C); await suonate(); await C.evaluate(FERMA); await C.evaluate("() => { FM.invia('Ultima cosa'); }"); atteso(await finche(C, "() => _ferma.length > 0", None, 4000) and await suonate(T.Q) == [[]], 'sta preparando le buste')
        await riaperta(C); v = await arriva(T.Q); atteso(len(v) == 1 and v[0]['da'] == 'Carlo', f'chiusa in quel momento: suona alla riapertura: {len(v)}'); await C.evaluate("() => FM.sync()"); await C.wait_for_timeout(500); atteso(await suonate(T.Q) == [[]], 'una volta sola')
        # un altro controllo intanto che prepara non fa suonare due volte; e un messaggio scritto intanto non resta indietro
        await C.evaluate(FERMA); await C.evaluate("() => { FM.invia('Prima'); }"); atteso(await finche(C, "() => _ferma.length > 0", None, 4000), 'sta preparando'); n = await C.evaluate("() => _ferma.length"); await C.evaluate("() => FM.sync()"); await C.wait_for_timeout(300); await C.evaluate(LASCIA); await C.wait_for_timeout(900)
        v, = await suonate(T.Q); atteso(len(v) == 1, f'due giri insieme: suona una volta ({n}): {len(v)}'); quanti = v and v[-1]['n'] or 0
        await C.evaluate(FERMA); await C.evaluate("() => { FM.invia('Seconda'); }"); atteso(await finche(C, "() => _ferma.length > 0", None, 4000), 'sta preparando'); await C.evaluate("() => { FM.invia('Terza'); }"); await C.wait_for_timeout(1200); await C.evaluate(LASCIA); await C.wait_for_timeout(1200)
        v, = await suonate(T.Q); atteso(1 <= len(v) <= 2 and v[-1]['n'] == quanti + 2 and await C.evaluate("() => localStorage['fm-c-suona']") in (None, '{}'), f'quello scritto intanto suona anche lui, e non resta niente in sospeso: {[x["n"] for x in v]} {quanti}')
        # un invito spostato di nuovo mentre preparava l'avviso del primo spostamento: suona una volta sola, quando è arrivato il secondo
        SPOSTA = "([id, g]) => { const v = FM.eventi().find(x => x.id === id), d = new Date(Date.now() + g * 864e5); FM.modificaEvento(id, { k: v.k, q: FM.iso(d) + 'T20:00', per: 'tutti' }); }"
        ev = await C.evaluate(NUOVO, [8, '20:00', {}]); await C.wait_for_timeout(700); await suonate(); await C.evaluate(FERMA); await C.evaluate(SPOSTA, [ev, 9]); atteso(await finche(C, "() => _ferma.length > 0", None, 4000), 'sta preparando'); await C.evaluate(SPOSTA, [ev, 10]); await C.evaluate(LASCIA); await C.wait_for_timeout(1800)
        v, = await suonate(T.Q); atteso([x.get('e') for x in v] == ['sc'] and await C.evaluate("() => localStorage['fm-c-suona']") in (None, '{}'), f'spostato due volte di fila: {[x.get("e") for x in v]}')
        QUANDO = "id => { const x = FM.mio().cene.find(x => x.id === id); return Math.floor(x.m || x.t); }"; parla = lambda v, q: len(v) == 1 and v[0].get('e') == 'sc' and dict(zip(v[0]['i'], v[0]['o'])).get(ev) == q
        q = await C.evaluate(QUANDO, ev); atteso(parla(v, q), f'la busta parla del secondo spostamento: {v} {q}')
        # e se il secondo ci mette a partire, l'avviso lo aspetta: chi aprisse l'app per il primo troverebbe un giorno che non vale più, e del secondo non saprebbe niente
        async def adagio(r): await asyncio.sleep(1.2 if r.request.method == 'PATCH' else 0); await r.fallback()
        await C.evaluate(FERMA); await C.evaluate(SPOSTA, [ev, 11]); atteso(await finche(C, "() => _ferma.length > 0", None, 4000), 'sta preparando'); await C.route('https://api.github.com/**', adagio); await C.evaluate(SPOSTA, [ev, 12]); await C.evaluate(LASCIA); await C.wait_for_timeout(600)
        atteso(await suonate(T.Q) == [[]], 'il secondo non è ancora arrivato: non suona niente'); await C.wait_for_timeout(2200); await C.unroute('https://api.github.com/**'); v, = await suonate(T.Q); q = await C.evaluate(QUANDO, ev); atteso(parla(v, q), f'arrivato il secondo suona, una volta: {v} {q}')
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
