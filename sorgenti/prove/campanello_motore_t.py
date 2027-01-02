"""Campanello · il motore (motore.js): senza campanello tutto resta com'era; Regia lo collega; chi attiva il pallino iscrive il suo telefono; chi manda un messaggio fa
suonare gli altri, dopo che il messaggio è arrivato nello spazio di famiglia, con dentro le ore di quello che ognuno ha da leggere e il nome di chi ha scritto. Se il servizio non risponde
il messaggio arriva lo stesso, e si riprova."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
SUO = "k => { const d = k ? FM.tutti()[k] : FM.mio(); return Object.entries((d || {}).push || {}); }"
ORE = "() => FM.messaggi().map(m => m.t)"
GETTONE = """async ([t, k, aud]) => { const [h, p, s] = t.split('.'), leggi = x => JSON.parse(new TextDecoder().decode(da64(x))), key = await crypto.subtle.importKey('raw', da64(k), { name: 'ECDSA', namedCurve: 'P-256' }, false, ['verify']);
  return [leggi(h), leggi(p), await crypto.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, key, da64(s), new TextEncoder().encode(h + '.' + p)), da64(s).length]; }"""
async def errore(P, js, arg=None):
    return await P.evaluate("async ([js, a]) => { try { await (0, eval)('(' + js + ')')(a); return ''; } catch (e) { return e.message; } }", [js, arg])
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); A, eA = await persona(b, R, 'a'); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, A, B, C, R); gid = await R.evaluate("() => FM.cfg().gist")
        for P in (A, B, C, R): await altrove(P)

        # 1. nessun campanello: come prima. Il pallino si attiva senza iscrivere il telefono a niente, i messaggi non chiamano nessuno
        atteso([await P.evaluate("() => [FM.campanello.collegato(), FM.campanello.possibile(), FM.campanello.acceso()]") for P in (R, B)] == [[False] * 3] * 2, 'senza campanello non c\'è niente da attivare')
        await attiva(A); atteso(await A.evaluate("() => FM.badgeOk()") and await telefono(A) is None and await A.evaluate(SUO) == [], 'senza campanello il pallino non iscrive il telefono agli avvisi')
        await manda(R, 'Ciao a tutti'); await allinea(A, B, C); atteso(CF['viste'] == [], f'senza campanello nessuna richiesta: {CF["viste"]}')

        # 2. Regia: l'indirizzo si controlla prima di salvarlo, e finché non va non si salva niente; la chiave della famiglia nasce quando si collega
        CF['O'] = await officina(b)
        for ind, parola in (('ciao', 'workers.dev'), ('https://campana.example.com', 'workers.dev'), ('http://127.0.0.1/', 'workers.dev')):
            e = await errore(R, "u => FM.campanello.collega(u)", ind); atteso(parola in e and CF['viste'] == [], f'indirizzo «{ind}» rifiutato senza chiamare nessuno: {e}')
        CF['giù'] = True; e = await errore(R, "u => FM.campanello.collega(u)", CAMPANA); atteso('non risponde' in e and not await R.evaluate("() => FM.campanello.collegato()"), f'servizio che non risponde: {e}'); CF['giù'] = False
        await CF['O'].evaluate("() => { window.SERVIZIO = { fetch: async () => new Response('Hello World!') }; }"); e = await errore(R, "u => FM.campanello.collega(u)", CAMPANA); atteso('codice' in e and not await R.evaluate("() => FM.campanello.collegato()"), f'servizio senza il nostro codice: {e}')
        atteso(await R.evaluate("() => FM.mio().campanello") is None, 'finché non si collega non si salva niente'); CF['viste'].clear()
        await monta(CF['O']); await R.evaluate("u => FM.campanello.collega(u)", 'campana.Prova.workers.dev/ '); chiave, segreta = await R.evaluate("() => [FM.mio().campanello.k, FM.mio().campanello.d]"); await allinea(R, A, B, C)
        atteso(re.fullmatch(r'[\w-]{87}', chiave) is not None and re.fullmatch(r'[\w-]{43}', segreta) is not None and [json.loads(x['corpo']) for x in CF['viste']] == [{'k': chiave, 'b': []}], f'collegando nasce la chiave; al servizio si chiede solo «ci sei?», e la chiave segreta non esce: {[x["corpo"][:60] for x in CF["viste"]]}')
        atteso([await P.evaluate("() => FM.campanello.collegato()") for P in (R, A, B, C)] == [True] * 4 and await R.evaluate("() => FM.mio().campanello.u") == CAMPANA, 'collegato: lo sanno tutti, e l\'indirizzo è scritto per bene anche se incollato a metà')
        atteso([await P.evaluate("() => [FM.campanello.possibile(), FM.campanello.acceso()]") for P in (A, B)] == [[True, False]] * 2, 'collegato, ma ognuno deve ancora attivarlo sul suo telefono (anche chi aveva già il pallino)')
        atteso(await telefono(A) is None and await B.evaluate("() => _push.chieste") == 0, 'nessun telefono si iscrive da solo'); CF['viste'].clear()

        # 3. B e C attivano: l'iscrizione va nel loro file, con la chiave della famiglia
        await attiva(B); await attiva(C); t = await telefono(B); S = await B.evaluate(SUO)
        atteso(t['k'] == chiave and len(S) == 1 and S[0][1]['e'] == t['e'] and S[0][1]['p'] == t['p'] and S[0][1]['a'] == t['a'] and S[0][1]['t'] > 0, f'l\'iscrizione di B sta nel suo file: {S}'); atteso(await B.evaluate("() => [FM.campanello.acceso(), _push.iscritte]") == [True, 1], 'B: acceso')
        atteso(t['d'] not in json.dumps(await B.evaluate("() => FM.mio()")), 'la chiave segreta del telefono resta al telefono')
        await allinea(R, A, B, C); atteso(await R.evaluate("() => FM.campanello.chi()") == [['r', 0], ['a', 0], ['b', 1], ['c', 1]], f'Regia vede chi l\'ha attivato: {await R.evaluate("() => FM.campanello.chi()")}')

        # 4. Marco scrive: suonano B e C (non A, che non ha attivato), dopo che il messaggio è nello spazio di famiglia
        scritto = {}
        async def segna(route): scritto.setdefault('spazio', impronta(gid)); await route.fallback()
        await R.context.route(re.compile(r'workers\.dev'), segna); await manda(R, 'Stasera pizza da Bice?'); atteso(await finche(R, "() => !Object.keys(JSON.parse(localStorage['fm-r-suona'] || '{}')).length"), 'suonato')
        ore = await R.evaluate(ORE); sa, sb, sc = await suonate(A, B, C); atteso(sa == [] and len(sb) == 1 and len(sc) == 1 and len(suonate.tutte) == 2, f'suonano solo i telefoni che l\'hanno attivato: {sa} {sb} {sc}')
        atteso(sb[0]['m'] == ore and sb[0]['m'] == sc[0]['m'] and len(ore) == 2, f'dentro ci sono le ore dei messaggi da leggere (anche quello di prima): {sb[0]} {ore}'); atteso(set(sb[0]) == {'f', 'm', 'n', 'da', 'w'} and sb[0]['n'] == 2 and sb[0]['da'] == 'Marco', f'e il nome di chi ha scritto, nient\'altro: {sb[0]}')
        atteso(scritto.get('spazio') == impronta(gid), 'si suona quando il messaggio è già arrivato nello spazio')
        q = CF['viste']; atteso([len(json.loads(x['corpo'])['b']) for x in q] == [1, 1] and all(x['metodo'] == 'POST' and x['h'].get('content-type', '').startswith('text/plain') and 'referer' not in x['h'] and 'cookie' not in x['h'] and 'authorization' not in x['h'] for x in q), f'una richiesta per telefono, semplice e senza riferimenti: {q[0]["h"] if q else q}')
        corpo = json.loads(q[0]['corpo']); atteso(set(corpo) == {'k', 'b'} and corpo['k'] == chiave and not re.search(r'pizza|Anna|Bice|Carlo|Marco|ghp_', q[0]['corpo']) and segreta not in q[0]['corpo'], 'al servizio non arrivano nomi, testi né chiavi segrete')
        atteso(len({len(x[2]) for x in corpo['b']}) == 1, 'le buste sono lunghe uguali: dalla lunghezza non si capisce niente'); lunga = len(corpo['b'][0][2])
        h, p, buona, n = await CF['O'].evaluate(GETTONE, [corpo['b'][0][1], chiave, 'x']); ora_ = datetime.datetime.now().timestamp()
        atteso(h == {'typ': 'JWT', 'alg': 'ES256'} and buona and n == 64, f'firma valida per la chiave della famiglia: {h} {buona} {n}'); atteso(p['aud'] == 'https://web.push.apple.com' and ora_ + 3600 < p['exp'] < ora_ + 86400 and p['sub'] == CAMPANA and set(p) == {'aud', 'exp', 'sub'}, f'la firma vale per Apple, per meno di un giorno, e non dice chi siamo: {p}')

        # 5. ognuno il suo conto: C legge, poi arriva un altro messaggio
        await chat(C); await C.wait_for_timeout(700); await altrove(C); await C.wait_for_timeout(300); await allinea(C); await suonate(); CF['viste'].clear()
        await manda(R, 'Alle otto'); await R.wait_for_timeout(500); ore = await R.evaluate(ORE); sb, sc = await suonate(B, C)
        atteso(len(sb) == 1 and sb[0]['m'] == ore[-3:] and len(sc) == 1 and sc[0]['m'] == ore[-1:] and sc[0]['f'] == ore[-2], f'B ne ha tre da leggere, C uno: {sb} {sc}'); atteso([len(x[2]) for v in CF['viste'] for x in json.loads(v['corpo'])['b']] == [lunga] * 2, 'la busta è lunga uguale anche con più messaggi')
        # B risponde: suona C; a sé stesso mai, a Marco no finché non l'attiva
        await allinea(B); await manda(B, 'Ci sono'); await B.wait_for_timeout(500); sb, sc, sr = await suonate(B, C, R); atteso((len(sb), len(sc), len(sr)) == (0, 1, 0), f'B scrive: suona solo C: {len(sb)} {len(sc)} {len(sr)}')
        await attiva(R); await allinea(B, C); await manda(B, 'Porto il dolce'); await B.wait_for_timeout(500); sb, sc, sr = await suonate(B, C, R); atteso((len(sb), len(sc), len(sr)) == (0, 1, 1) and len(sr[0]['m']) == 2, f'attivato anche da Marco, suona anche lui: {len(sb)} {len(sc)} {sr}')

        # 6. che cosa fa suonare: messaggi, proposte e sondaggi nuovi. Non le correzioni, le reazioni, i voti, l'«in alto», le decisioni, quello che si elimina
        await allinea(R, B, C); CF['viste'].clear(); mid = await B.evaluate("() => FM.messaggi().filter(m => m.da === 'b').pop().id")
        await B.evaluate("async mid => { FM.modificaMsg(mid, 'Porto la torta'); FM.reagisci(mid, '❤️'); FM.fissa(mid); await FM.sync(); }", mid); await B.wait_for_timeout(900); atteso(CF['viste'] == [], f'correzioni, reazioni e «in alto» non fanno suonare: {len(CF["viste"])}')
        await B.evaluate("() => FM.sondaggio('Dolce?', ['Torta', 'Gelato'])"); await B.evaluate("() => FM.sync()"); await B.wait_for_timeout(500); atteso(len(CF['viste']) == 2, f'un sondaggio nuovo fa suonare i due telefoni: {len(CF["viste"])}'); CF['viste'].clear()
        await B.evaluate("async () => { const m = FM.messaggi().find(x => x.sd); FM.vota(m.id, 0); FM.decidi(m.id, 0); await FM.sync(); }"); await B.wait_for_timeout(900); atteso(CF['viste'] == [], 'voti e decisioni no')
        await B.evaluate("() => { const d = new Date(Date.now() + 3 * 864e5); FM.proponi({ k: 'cena', q: FM.iso(d) + 'T20:00', d: 'da noi' }); return FM.sync(); }"); await B.wait_for_timeout(500); atteso(len(CF['viste']) == 2, 'una proposta nuova fa suonare i due telefoni'); CF['viste'].clear()
        await B.evaluate("mid => { FM.eliminaMsg(mid); return FM.sync(); }", mid); await B.wait_for_timeout(900); atteso(CF['viste'] == [], 'eliminare un messaggio non fa suonare'); await suonate()

        # 7. senza rete non suona niente; quando il messaggio parte davvero, sì
        await stacca(B); await manda(B, 'Arrivo tardi'); await B.wait_for_timeout(300); atteso(CF['viste'] == [], 'senza rete il messaggio aspetta e non suona nessuno'); await riattacca(B); await B.evaluate("() => FM.sync()"); await B.wait_for_timeout(500); sc, = await suonate(C); atteso(len(sc) == 1, f'tornata la rete il messaggio parte e fa suonare, una volta: {len(sc)}')
        # il servizio non risponde: il messaggio arriva lo stesso; si riprova al controllo dopo, anche se intanto l'app è stata chiusa e riaperta
        CF['giù'] = True; await manda(B, 'Ho finito adesso'); await B.wait_for_timeout(400); await allinea(C); atteso('Ho finito adesso' in await C.evaluate("() => FM.messaggi().pop().x") and await B.evaluate("() => FM.stato.fase") == 'ok', 'il campanello guasto non ferma i messaggi')
        atteso(len(await B.evaluate("() => Object.keys(JSON.parse(localStorage['fm-b-suona'] || '{}'))")) == 1, 'resta segnato che è da suonare'); CF['giù'] = False; await riaperta(B); sc, = await suonate(C); atteso(len(sc) == 1, f'riaperta l\'app si riprova, e suona una volta sola: {len(sc)}')
        await B.evaluate("() => FM.sync()"); await B.wait_for_timeout(400); sc, = await suonate(C); atteso(sc == [], 'e poi basta')
        # dopo un giorno non ha più senso
        CF['giù'] = True; await manda(B, 'Notizia vecchia'); await B.wait_for_timeout(300); CF['giù'] = False; await B.evaluate("() => { const m = FM.mio().msgs.slice(-1)[0]; m.t -= 25 * 3600000; }"); await B.evaluate("() => FM.sync()"); await B.wait_for_timeout(500)
        atteso((await suonate(C)) == [[]] and await B.evaluate("() => localStorage['fm-b-suona']") == '{}', 'passato un giorno non si suona più, e non resta in lista')
        # Apple ha un guasto: si riprova; se invece dice no a uno solo, pazienza
        await CF['O'].evaluate("() => { window.RISPOSTA = 503; }"); await manda(B, 'Prova uno'); await B.wait_for_timeout(400); await suonate(); await CF['O'].evaluate("() => { window.RISPOSTA = 201; }"); await B.evaluate("() => FM.sync()"); await B.wait_for_timeout(3400); atteso(len((await suonate(C))[0]) == 1, 'Apple non risponde bene: si riprova dopo tre secondi')
        e = (await telefono(C))['e']; await CF['O'].evaluate("e => { window.RISPOSTA = u => u === e ? 410 : 201; }", e); await manda(B, 'Prova due'); await B.wait_for_timeout(400); await suonate(); await B.evaluate("() => FM.sync()"); await B.wait_for_timeout(400); atteso((await suonate(R, C)) == [[], []], 'un telefono che non c\'è più non fa suonare gli altri due volte')
        # chi scrive segna che quel telefono non riceve più, e non gli manda altro finché non si è iscritto da capo: lo fa da solo appena lì si apre l'app (campanello_controllo_t)
        await manda(B, 'Prova due e mezza'); await B.wait_for_timeout(400); atteso([len(x) for x in await suonate(R, C)] == [1, 0], 'a un telefono che per Apple non c\'è più non si manda altro')
        await allinea(C); atteso(await finche(C, "e => { const x = JSON.parse(localStorage._push || 'null'); return !!x && x.e !== e && Object.values(FM.mio().push).some(y => y.e === x.e); }", e, 6000), 'il telefono segnalato si iscrive da capo'); await allinea(C, B, R); e = (await telefono(C))['e']; await suonate()
        # uno solo non ha risposto: si riprova solo con lui, anche se intanto l'app è stata chiusa; gli altri non sentono due volte la stessa cosa. Un messaggio nuovo suona a tutti
        QUANTE = "() => Object.keys(JSON.parse(localStorage['fm-b-suona'] || '{}')).length"
        await CF['O'].evaluate("e => { window.RISPOSTA = u => u === e ? 503 : 201; }", e); await manda(B, 'Prova tre'); await B.wait_for_timeout(400); atteso([len(x) for x in await suonate(R, C)] == [1, 1] and await B.evaluate(QUANTE) == 1, 'uno 201 e l\'altro 503: resta da riprovare')
        await riaperta(B); atteso([len(x) for x in await suonate(R, C)] == [0, 1] and await B.evaluate(QUANTE) == 1, 'riaperta l\'app si riprova solo con chi non ha ricevuto'); await B.evaluate(TOGLI); await altrove(B)
        await manda(B, 'Prova quattro'); await B.wait_for_timeout(400); atteso([len(x) for x in await suonate(R, C)] == [1, 1] and await B.evaluate(QUANTE) == 2, 'un messaggio nuovo: una busta a testa')
        await CF['O'].evaluate("() => { window.RISPOSTA = 201; }"); await riaperta(B); atteso([len(x) for x in await suonate(R, C)] == [0, 1] and await B.evaluate(QUANTE) == 0, 'adesso risponde: suona solo lui, una volta'); await B.evaluate(TOGLI); await altrove(B)
        # un messaggio scritto mentre quello prima sta ancora partendo: la prima busta conta solo quelli già arrivati nello spazio di famiglia, e il secondo suona quando è arrivato anche lui
        async def lenta(r): await asyncio.sleep(0.7 if r.request.method == 'PATCH' else 0); await r.fallback()
        await B.route('https://api.github.com/**', lenta); await B.evaluate("() => { FM.invia('Primo'); window._giro = FM.sync(); }"); await B.wait_for_timeout(350); await B.evaluate("() => { FM.invia('Secondo'); return window._giro; }"); await finche(B, "() => !Object.keys(JSON.parse(localStorage['fm-b-suona'])).length", None, 6000); await B.wait_for_timeout(300); await B.unroute('https://api.github.com/**')
        uno, due = [next(m for m in await B.evaluate("() => FM.messaggi().map(m => [m.x, m.t])") if m[0] == x)[1] for x in ('Primo', 'Secondo')]; sc, = await suonate(C); atteso([x['m'][-1] for x in sc] == [uno, due] and [x['n'] for x in sc] == [sc[0]['n'], sc[0]['n'] + 1], f'due buste, ognuna con quello che c\'è già: {[(x["n"], x["m"][-2:]) for x in sc]} {uno} {due}')

        # 8. tre messaggi di fila: una richiesta sola, col conto giusto
        CF['viste'].clear(); await manda(B, 'uno', 'due', 'tre'); await B.wait_for_timeout(500); s = await suonate(R, C); atteso([len(x) for x in s] == [1, 1], f'tre messaggi partiti insieme suonano una volta: {[len(x) for x in s]}')

        # 9. scollegato da Regia: nessuno suona più, e si torna a com'era; ricollegato, riparte senza riattivare
        n0 = await C.evaluate("() => _push.iscritte"); await R.evaluate("() => FM.campanello.scollega()"); await allinea(R, B, C); CF['viste'].clear(); await manda(B, 'Silenzio'); await B.wait_for_timeout(400); atteso(CF['viste'] == [] and [await P.evaluate("() => [FM.campanello.collegato(), FM.campanello.possibile(), FM.campanello.acceso()]") for P in (R, B)] == [[False] * 3] * 2, 'scollegato: non suona più nessuno')
        await R.evaluate("u => FM.campanello.collega(u)", CAMPANA); atteso(await R.evaluate("() => FM.mio().campanello.k") == chiave, 'ricollegando la chiave è la stessa'); await allinea(R, B, C); await suonate(); await manda(B, 'Di nuovo'); await B.wait_for_timeout(500); atteso([len(x) for x in await suonate(R, C)] == [1, 1] and await C.evaluate("() => [FM.campanello.acceso(), _push.iscritte]") == [True, n0], 'ricollegato: suona di nuovo, senza riattivare niente')
        print('errori', eR, eA, eB, eC); await b.close()
asyncio.run(main())
