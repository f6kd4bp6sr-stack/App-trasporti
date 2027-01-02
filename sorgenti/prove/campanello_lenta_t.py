"""Campanello · la rete lenta e la memoria piena (2/1/2027).
- spedire può essere molto più lento che leggere: un invio interrotto perché troppo lento si rifà con più tempo, e una lettura riuscita non fa dimenticare che spedire è lento. Lo stesso col servizio
  del campanello: risponde subito «ci sono», ma una busta può metterci di più;
- il primo collegamento di un telefono, se la prima risposta tarda, aspetta quella dopo: non dice «non riuscito» a chi è collegato;
- con la memoria del telefono piena, riaprendo senza rete, gli avvisi da mandare non si buttano, un invito messo lì suona lo stesso e il numero sull'icona non si cancella;
- la busta si prepara all'ultimo momento: una rimasta in attesa non può arrivare dopo una più nuova dicendo di meno (a un telefono spento resta l'ultima)."""
import os, time
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
API, U = 'https://api.github.com/**', re.compile(r'^https://campana\.prova\.workers\.dev')
VELOCE = """n => { const st = window.setTimeout, or = Date.now.bind(Date), da = or(); window._normale = () => { Date.now = or; window.setTimeout = st; };
  Date.now = () => da + (or() - da) * n; window.setTimeout = (f, ms, ...a) => st(f, ms >= 2500 ? ms / n : ms, ...a); }""" # un telefono per cui il tempo passa n volte più in fretta: trenta secondi si provano in tre
SVELTO = "(() => { const st = window.setTimeout; window.setTimeout = (f, ms, ...a) => st(f, ms >= 5000 ? ms / 20 : ms, ...a); })()"
RIEMPI = "() => { let i = 0; for (const lungo of [200000, 20000, 2000, 200, 20, 2]) for (;;) { try { localStorage.setItem('zz' + i, 'x'.repeat(lungo)); i++; } catch (e) { break; } } return i; }"
SUONA = "() => [localStorage['fm-b-suona'] || '{}', !!localStorage['fm-b-tutti']]"
class Lento:
    """quello che un telefono spedisce (quale: 'PATCH' a GitHub, 'POST' al servizio) ci mette s secondi; se l'app intanto lascia perdere non arriva"""
    def __init__(t, P, s): t.P, t.s, t.giri, t.via = P, s, [], set(); P.on('requestfailed', lambda r: t.via.add(r))
    async def gira(t, route):
        r = route.request
        if r.method != 'PATCH' and not (r.method == 'POST' and json.loads(r.post_data or '{}').get('b')): return await route.fallback()
        v = [r.method, 'in viaggio']; t.giri.append(v); da = time.monotonic()
        while time.monotonic() - da < t.s:
            await asyncio.sleep(.05)
            if r in t.via: v[1] = 'interrotto'; return
        v[1] = 'arrivato'; await route.fallback()
    def esiti(t, m, da=0): return [e for x, e in t.giri if x == m][da:]
async def giu(route): await route.abort('internetdisconnected')
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); await assegna(R, 'c'); await allinea(R, B, R)
        for P in (R, B): await altrove(P)
        await collega(b, R); await allinea(B); await attiva(R); await attiva(B); await allinea(R, B, R, B); await suonate(); t0 = time.monotonic()

        # 1. spedire ci mette trenta secondi, leggere niente: il primo invio si interrompe a ventiquattro, il secondo ha più tempo e arriva. Quello dopo non si interrompe più
        L = Lento(B, 3); await B.context.route(API, L.gira); await B.context.route(U, L.gira); await B.evaluate(VELOCE, 10)
        for testo, attesi in (('Linea lenta', ['interrotto', 'arrivato']), ('Ancora lenta', ['arrivato'])):
            nP, nS = len(L.esiti('PATCH')), len(L.esiti('POST')); await B.evaluate('x => { FM.invia(x); }', testo); da = time.monotonic(); s = []
            while not s and time.monotonic() - da < 16: await R.wait_for_timeout(300); s, = await suonate(R)
            await R.wait_for_timeout(300); await allinea(R); atteso(testo in json.dumps(await R.evaluate("() => FM.messaggi().map(m => m.x)")), f'«{testo}» arriva: {L.giri}')
            atteso(L.esiti('PATCH', nP) == attesi and L.esiti('POST', nS) == attesi and len(s) == 1, f'«{testo}»: a GitHub {L.esiti("PATCH", nP)}, al servizio {L.esiti("POST", nS)}, avvisi {len(s)}')
        await B.context.unroute(API, L.gira); await B.context.unroute(U, L.gira); await B.evaluate("() => _normale()"); await allinea(R, B)

        # 2. un telefono nuovo: la prima risposta dello spazio di famiglia tarda, e l'app la richiede. Chi aspetta vede l'app aprirsi, non «non riuscito»
        gid = await R.evaluate('() => FM.cfg().gist'); link = await R.evaluate("() => FM.linkInstallazione('c')"); C, eC = await ctx(b); await C.context.add_init_script(SVELTO); await C.goto(link); await C.wait_for_timeout(500)
        await C.click('[data-a=b]'); await C.click('[data-a=ok]'); await C.wait_for_timeout(300); await C.fill('#cod', C.url); tarda = [1]
        async def tardi(route):
            if route.request.method == 'GET' and route.request.url.endswith('/gists/' + gid) and tarda[0]:
                tarda[0] = 0; await asyncio.sleep(1.5)
                try: return await route.fallback()
                except Exception: return # l'app l'ha già lasciata perdere
            await route.fallback()
        await C.context.route(API, tardi); await C.evaluate("() => { window._detti = new Set(); setInterval(() => { const e = document.querySelector('#err'); if (e && e.innerText) _detti.add(e.innerText); }, 20); }"); await C.click('[data-a=inc]')
        ok = await finche(C, "() => FM.stato.fase === 'ok' && !document.querySelector('[data-a=inc]')", None, 6000); detti = await C.evaluate('() => [..._detti]'); atteso(ok and not tarda[0] and not [x for x in detti if 'iuscito' in x], f'primo collegamento con la risposta lenta: aperta {ok}, intanto ha detto {detti}')
        await C.context.close()

        # 3. una busta cade per strada: dopo tre secondi si chiede al servizio se c'è, e mentre risponde Bice chiama tutti. L'ultima busta che parte dice tutto, anche la chiamata
        cade, chiede = [1], asyncio.Event(); await B.wait_for_timeout(300); await suonate()
        async def servizio(route):
            pieno = json.loads(route.request.post_data or '{}').get('b')
            if pieno and cade[0]: cade[0] = 0; return await route.abort('connectionreset')
            if not pieno: chiede.set(); await asyncio.sleep(1.5)
            await route.fallback()
        await B.context.route(U, servizio); await B.evaluate("() => { FM.invia('Arrivo'); }"); await asyncio.wait_for(chiede.wait(), 9); await B.evaluate("() => { FM.chiamaTutti(0); }"); await B.wait_for_timeout(3000); s, = await suonate(R)
        tanti = await R.evaluate("async () => { await FM.sync(); return FM.nonLetti(); }"); atteso(len(s) == 2 and all(x['n'] == tanti and (x.get('c') or ['', '', ''])[2] == 'È pronto in tavola!' for x in s), f'le buste partite dopo la domanda dicono tutte e due tutto ({tanti} da leggere): {[(x["n"], x.get("c")) for x in s]}')
        # un messaggio tolto mentre si aspettava quella risposta non suona
        cade[0] = 1; chiede.clear(); await B.evaluate("() => { FM.invia('Lo tolgo'); }"); await asyncio.wait_for(chiede.wait(), 9); await B.evaluate("() => { FM.eliminaMsg(FM.messaggi().find(m => m.x === 'Lo tolgo').id); }"); await B.wait_for_timeout(2600); s, = await suonate(R); atteso(s == [], f'tolto prima che la busta ripartisse: {s}')
        await B.context.unroute(U, servizio); await allinea(B, R)

        # 4. memoria piena: la copia dei dati degli altri non ci sta più, e riaprendo senza rete l'app non sa se il campanello è collegato. Gli avvisi da mandare restano, e un invito messo lì suona anche lui
        await B.evaluate("() => caches.open('fm-campana').then(c => c.put('campana-stato', new Response(JSON.stringify({ f: 0, v: [], m: [Date.now() - 1000], x: 0, i: [], k: 1, g: [], b: Date.now() }))))")
        await B.evaluate(RIEMPI); await B.context.route(API, giu); CF['giù'] = True; await B.evaluate("() => { FM.invia('A memoria piena'); }"); await B.wait_for_timeout(400); prima = await B.evaluate(SUONA)
        atteso(json.loads(prima[0]) and not prima[1], f'l\'avviso aspetta, la copia dei dati degli altri è andata: {prima}') # se no questa prova non dice niente
        await B.reload(); await finche(B, "() => window.FM && FM.stato.fase === 'errore'", None, 12000); await B.wait_for_timeout(400); atteso(json.loads((await B.evaluate(SUONA))[0]) == json.loads(prima[0]), f'riaperta senza rete l\'avviso aspetta ancora: {await B.evaluate(SUONA)}')
        await B.evaluate('() => FM.sync()'); await B.wait_for_timeout(200); pal = await B.evaluate('() => _pal'); atteso(0 not in pal and None not in pal, f'il numero sull\'icona non si cancella: {pal}')
        await B.evaluate("() => { const d = new Date(Date.now() + 5 * 864e5); FM.nuovoEvento({ k: 'cena', q: FM.iso(d) + 'T20:00', d: '', per: 'tutti' }); }"); await B.wait_for_timeout(300); q = json.loads((await B.evaluate(SUONA))[0]); atteso(len(q) == 2 and any(k.startswith('e:') for k in q), f'anche l\'invito aspetta: {q}')
        await B.context.unroute(API, giu); CF['giù'] = False; await B.evaluate("() => FM.sync()"); await B.wait_for_timeout(1200); s, = await suonate(R); await allinea(R)
        atteso(len(s) == 1 and s[0].get('e') == 'nc' and len(s[0].get('i') or []) == 1 and s[0]['n'] >= 1, f'tornata la rete suona, e dice del messaggio e dell\'invito: {s}'); atteso(json.loads((await B.evaluate(SUONA))[0]) == {}, 'e non aspetta più niente')
        print('errori', eR, eB, eC, round(time.monotonic() - t0), 's'); await b.close()
asyncio.run(main())
