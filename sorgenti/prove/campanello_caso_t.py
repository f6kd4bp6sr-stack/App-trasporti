"""Campanello · quello che ha trovato una famiglia simulata a caso, e la risposta data sotto la data di prima (2/1/2027). Avvisi veri del browser.
- una chiamata eliminata da chi l'aveva fatta non torna negli avvisi dopo; se non è stata eliminata resta lei in vista;
- l'avviso di un invito parla dell'invito, non dei messaggi già letti;
- un invito che GitHub non ha ancora preso non si annuncia: suona quando è arrivato davvero;
- un avviso arrivato senza che l'app aperta lo sappia: toccando qualcosa e uscendo subito, numero e avviso restano (app personali e app di Marco);
- un messaggio già arrivato e poi corretto tiene la sua ora, anche se GitHub sta dando ancora la copia di prima;
- una risposta a un invito vale per com'era quando si è risposto: data senza rete sotto il giorno di prima, si chiede di nuovo;
- con l'orologio di chi sposta avanti di qualche minuto, la risposta vale lo stesso; e due che rispondono insieme hanno ore diverse, e suonano tutti e due."""
import os, copy
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
NUOVO = "async ([g, n]) => { const d = new Date(Date.now() + g * 864e5), e = FM.nuovoEvento({ k: 'cena', q: FM.iso(d) + 'T20:00', n, per: 'tutti' }); await FM.sync(); return e.id; }"
CAMBIA = "([k, g]) => { const d = new Date(Date.now() + g * 864e5), x = FM.mio().cene.find(x => x.id === k); FM.modificaEvento(k, Object.assign({}, x, { q: FM.iso(d) + 'T21:00' })); return FM.sync(); }"
AVANTI = "() => { const n = Date.now.bind(Date); Date.now = () => n() + 180000; }" # l'orologio di questo telefono tre minuti avanti (finché non si riapre l'app)
# l'icona è una sola: conta l'ultimo numero chiesto, dall'app o dal service worker
SEGNA = "() => { if (self._icona) return; self._icona = []; for (const f of ['setAppBadge', 'clearAppBadge']) { const v = navigator[f]; Object.defineProperty(navigator, f, { configurable: true, value: async n => { _icona.push([performance.timeOrigin + performance.now(), n || 0]); return v.call(navigator, n); } }); } }"
async def icona(T): l = (await T.P.evaluate('() => self._icona || []')) + (await T.W.evaluate('() => self._icona || []')); return sorted(l)[-1][1] if l else None
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium'); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await schermo(P, 402, 874, 62, 34); await altrove(P)
        await collega(b, R); await allinea(B, C); await attiva(B); await attiva(R); await allinea(R, B, C, R); T = await Telefono().prepara(B, 'family/b/'); M = await Telefono().prepara(R, 'muoviti/'); await suonate()
        gid = await B.evaluate('() => FM.cfg().gist'); rete = {'giù': False, 'no': False, 'copia': None, 'campana': True}
        async def github(route):
            """GitHub: come sempre, senza rete (B), che non prende le scritture di Marco, oppure che a Marco dà una volta la copia di prima"""
            r = route.request
            if rete['giù'] and r.frame.page == B: return await route.abort('internetdisconnected')
            if r.frame.page == R and rete['no'] and r.method == 'PATCH': return await route.fulfill(status=502, headers={'Access-Control-Allow-Origin': '*'}, body='{}')
            if r.frame.page == R and rete['copia'] and r.method == 'GET' and r.url.endswith('/gists/' + gid):
                v, rete['copia'] = rete['copia'], None; return await route.fulfill(status=200, headers={'Content-Type': 'application/json', 'ETag': 'W/"vecchia"', 'Access-Control-Expose-Headers': 'ETag'}, body=json.dumps({'id': gid, 'files': {k: {'content': x['content'], 'truncated': False} for k, x in v.items()}}))
            await route.fallback()
        async def servizio(route): await (route.fallback() if rete['campana'] else route.abort('connectionrefused'))
        for P in (B, R): await P.context.route('https://api.github.com/**', github)
        await R.context.route(re.compile(r'^https://[^/]*workers\.dev'), servizio)
        async def arriva(P=R, ms=450):
            """le buste partite per B fin qui arrivano al suo telefono: quello che portano, e l'ultimo avviso mostrato [titolo, testo, muto]"""
            await P.wait_for_timeout(ms); l, = await suonate(T.Q); await T.consegna(*l); v = (await T.W.evaluate('() => _mostrati.slice(-1)')) or [[None] * 3]; return l, v[0][:3]
        async def letto(P): await chat(P); atteso(await finche(P, "() => FM.nonLetti() === 0"), 'nella chat resta qualcosa da leggere'); await P.wait_for_timeout(200); await altrove(P)

        # 1. una chiamata a tutti fatta per sbaglio: finché c'è resta lei in vista; eliminata, chi l'aveva fatta scrive, e non c'è più per nessuno
        await T.chiudi(); via = await R.evaluate("async () => { const m = FM.chiamaTutti(0); await FM.sync(); return [m.id, m.x]; }"); _, a = await arriva(); atteso(a == ['🔔 Marco chiama tutti', via[1], False], f'la chiamata: {a}')
        await manda(R, 'Subito!'); _, a = await arriva(); atteso(a == ['🔔 Marco chiama tutti', via[1] + ' · 2 messaggi da leggere', False], f'la chiamata c\'è ancora, e resta in vista: {a}')
        await R.evaluate("i => { FM.eliminaMsg(i); return FM.sync(); }", via[0]); await manda(R, 'Scusate, ho sbagliato'); _, a = await arriva(); atteso(a == ['Marco ha scritto', '2 messaggi da leggere', False] and await T.numero() == 2, f'chiamata eliminata, poi chi l\'aveva fatta scrive: {a}, numero {await T.numero()}')
        await allinea(C); await manda(C, 'Va bene'); _, a = await arriva(C); atteso(a == ['Carlo ha scritto', '3 messaggi da leggere', False] and await T.numero() == 3, f'chiamata eliminata, poi scrive un altro: {a}, numero {await T.numero()}')

        # 2. letti i messaggi (chi li ha scritti non lo sa ancora), un invito: l'avviso parla di quello
        await T.apri(); await chat(B)
        for x in ('Ci vediamo domenica?', 'Da noi alle otto'): await manda(R, x); await arriva(); atteso(await finche(B, "() => FM.nonLetti() === 0"), f'B nella chat non legge «{x}»'); await B.wait_for_timeout(900)
        await R.evaluate(NUOVO, [5, 'Cena alfa']); l, a = await arriva(); atteso(l and l[-1]['m'] and a == ['Marco invita a una cena', 'Apri per rispondere', False], f'un invito dopo i messaggi già letti: {a} {l}'); await allinea(B); await altrove(B); await T.chiudi()

        # 3. un messaggio che il servizio non porta subito, e intanto un invito che GitHub non prende: la busta del messaggio non ne parla; arrivato davvero, suona
        rete['campana'] = False; await manda(R, 'Chi porta il pane?'); await R.wait_for_timeout(400); rete['campana'], rete['no'] = True, True; altra = await R.evaluate(NUOVO, [6, 'Cena beta']); l, a = await arriva(ms=4200)
        atteso(l and all(altra not in x.get('i', []) for x in l) and a[0] == 'Marco ha scritto', f'invito non ancora arrivato nello spazio: l\'avviso ne parla {l} {a}')
        rete['no'] = False; await R.evaluate("() => FM.sync()"); l, a = await arriva(); atteso(any(x.get('e') == 'nc' and x['i'][0] == altra for x in l) and a == ['Marco invita a una cena', 'Apri per rispondere · 1 messaggio da leggere', False], f'invito arrivato: {a} {l}')

        # 4. l'app è davanti, arriva un messaggio e il service worker non la trova: si tocca qualcosa (qui una risposta a un invito) e si esce subito. Il numero conta quel messaggio, e l'avviso resta
        await T.apri(); await letto(B); terza = await C.evaluate(NUOVO, [4, 'Cena gamma']); await allinea(B, R); await letto(R); await suonate()
        for t in (T, M): await t.P.evaluate(SEGNA); await t.W.evaluate(SEGNA); await t.W.evaluate("() => { self._trova = clients.matchAll; clients.matchAll = async () => []; }")
        prima = [await icona(t) or 0 for t in (T, M)]; quanti = await B.evaluate("() => FM.invitiAperti().length"); await manda(C, 'Porto io il dolce'); await C.wait_for_timeout(450); sb, sr = await suonate(B, R); await T.consegna(*sb); await M.consegna(*sr)
        for t, nome_, n in ((T, 'B', quanti), (M, 'Marco', 1)):
            await t.P.evaluate("k => { FM.rispondiCena(k, 'si'); }", terza); await t.P.wait_for_timeout(250); await t.P.evaluate(ESCE); await t.P.wait_for_timeout(350); s = await t.stato()
            atteso(await icona(t) == n and len(s['m']) == 1 and len(await t.avvisi()) == 1, f'{nome_}: arrivato un messaggio che l\'app non sa, risponde a un invito ed esce: numero {await icona(t)} (giusto {n}), avvisi {await t.avvisi()}, {s}')
            await t.P.evaluate(RIENTRA); await t.W.evaluate("() => { clients.matchAll = _trova; }")
        await allinea(B, R, C, R, B); await letto(B); await letto(R)

        # 5. Marco scrive, B legge, Marco corregge dopo pochi secondi e GitHub gli dà ancora la copia di prima: il messaggio tiene la sua ora, e a B non torna da leggere
        vecchia = copy.deepcopy(G[gid]); await manda(R, 'Ci vediamo alle oto'); await R.wait_for_timeout(300); await suonate(); await allinea(B); await letto(B); ORA = "() => { const m = FM.mio().msgs.slice(-1)[0]; return [m.id, m.t, m.x]; }"; i, t1, _ = await R.evaluate(ORA); rete['copia'] = vecchia
        await R.evaluate("async i => { FM.modificaMsg(i, 'Ci vediamo alle otto'); await FM.sync(); }", i); await R.wait_for_timeout(300); _, t2, x = await R.evaluate(ORA); await allinea(B); n = await B.evaluate("() => FM.nonLetti()"); atteso(rete['copia'] is None and t2 == t1 and x == 'Ci vediamo alle otto' and n == 0, f'messaggio arrivato e poi corretto: ora spostata di {t2 - t1}, da leggere {n}')
        atteso(await B.evaluate("i => FM.messaggi().find(m => m.id === i).x", i) == 'Ci vediamo alle otto', 'la correzione non arriva')

        # 6. C sposta la sua cena mentre B ha l'app chiusa. B la apre senza rete e risponde sotto il giorno di prima: tornata la rete si chiede di nuovo, e il numero non se n'è mai andato
        for P in (B, R, C): await P.evaluate("() => { for (const x of FM.invitiAperti()) FM.rispondiCena(x.id, 'si'); return FM.sync(); }")
        quarta = await C.evaluate(NUOVO, [3, 'Cena delta']); await allinea(B); await suonate(); await T.chiudi(); await C.evaluate(CAMBIA, [quarta, 6]); await arriva(C); rete['giù'] = True; await T.apri(); await B.click(f'[data-prs=si][data-c="{quarta}"]'); await B.wait_for_timeout(600)
        N = "() => _pal.length ? _pal[_pal.length - 1] : null"; atteso(await B.evaluate(N) in (None, 1) and len(await T.avvisi()) == 1, f'risposto senza rete sotto il giorno di prima: numero {await B.evaluate(N)}, avvisi {await T.avvisi()}')
        rete['giù'] = False; await allinea(B, B); await B.wait_for_timeout(300); riga = await B.evaluate("() => [...document.querySelectorAll('.arr-r')].map(e => e.innerText.replace(/\\s+/g, ' ')).find(t => t.includes('Cena delta')) || ''")
        atteso(await B.evaluate("() => FM.invitiAperti().map(x => x.id)") == [quarta] and await B.evaluate(N) in (None, 1) and 'cambiato' in riga, f'tornata la rete: da rispondere {await B.evaluate("() => FM.invitiAperti().length")}, numero {await B.evaluate(N)}, in Oggi «{riga}»')
        await B.evaluate("k => { FM.rispondiCena(k, 'si'); return FM.sync(); }", quarta); atteso(await B.evaluate("() => FM.invitiAperti().length") == 0 and await B.evaluate(N) == 0, f'risposto di nuovo, sotto il giorno giusto: {await B.evaluate("() => FM.invitiAperti().length")} {await B.evaluate(N)}')

        # 7. chi sposta ha l'orologio avanti di tre minuti: la risposta vale lo stesso. Poi scrive, e a lui rispondono in due insieme: ore diverse, due avvisi che suonano
        await C.evaluate(AVANTI); await C.evaluate(CAMBIA, [quarta, 7]); await allinea(B); a = await B.evaluate("() => FM.invitiAperti().length"); await B.evaluate("k => { FM.rispondiCena(k, 'forse'); return FM.sync(); }", quarta); n = await B.evaluate("() => FM.invitiAperti().length"); await allinea(C)
        suo = await C.evaluate("k => (FM.tutti().b.rsvp[k] || {}).s", quarta); atteso([a, n, suo] == [1, 0, 'forse'], f'orologio avanti di chi sposta: prima {a}, dopo la risposta {n}, C sa «{suo}»')
        await riaperta(C); await altrove(C); await B.evaluate(AVANTI); await manda(B, 'Chi viene a cena?'); await allinea(R, C); await letto(B); await suonate(); await T.chiudi(); await asyncio.gather(manda(R, 'Io sì'), manda(C, 'Anche io')); await R.wait_for_timeout(600); l, = await suonate(T.Q); await T.consegna(*l); v = [x[2] for x in await T.W.evaluate("n => _mostrati.slice(-n)", len(l))]
        await T.apri(); await allinea(B); ore = await B.evaluate("() => FM.messaggi().slice(-2).map(m => m.t)"); atteso(len(set(ore)) == 2 and len(l) == 2 and v == [False, False] and await T.numero() == 2, f'due risposte insieme: ore {ore}, muti {v}, numero {await T.numero()}')
        atteso(not (eR or eB or eC), f'errori {eR} {eB} {eC}'); await b.close()
asyncio.run(main())
