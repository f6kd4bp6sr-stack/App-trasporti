import os, time
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
"""Messaggi più svelti e più leggeri (26/12/2026).
Aprendo i Messaggi nell'app personale l'ultimo arrivato si vede subito (prima anche venti secondi dopo: si aspettava il controllo a tempo).
I controlli chiedono a GitHub «è cambiato qualcosa?»: rimandano l'impronta (ETag) dell'ultima risposta; se niente è cambiato arriva un 304 senza
contenuto e vale la copia in memoria, se qualcosa è cambiato arriva tutto, come prima. Ogni trenta «niente di nuovo» di fila si rilegge tutto
comunque; se la domanda non passa si scarica tutto, come prima; con un GitHub senza impronta non cambia niente. Il finto GitHub comune a tutte le prove
risponde già con l'impronta, come quello vero: qui sopra ce n'è uno uguale che in più tiene la storia delle letture e sa guastarsi.
Una famiglia inventata, GitHub finto, nessuna rete vera. I conti guardano la storia delle letture (P piena senza domanda, 3 «non è cambiato niente»,
F domanda con risposta piena, X domanda caduta), così un controllo a tempo capitato in mezzo non li sposta."""
VEDE = "x => [...document.querySelectorAll('.thread .msg')].some(e => e.innerText.includes(x))"
HA = "x => FM.messaggi().some(m => m.x.includes(x))"
LETTO = "x => { const m = FM.messaggi().find(m => m.x === x); return !!m && ((FM.mio().lett || {}).tutti || 0) >= m.t; }" # l'ho letto (il mio segno ci arriva)
SA = "t => (FM.tutti().a.lett || {}).tutti === t" # a chi guarda è arrivato il segno di A
NON_SA = "t => (FM.tutti().a.lett || {}).tutti !== t"
def conto(): return {'storia': [], 'byte': 0, 'scritte': 0}
def github_vero(c, rotto=None, impronte=True):
    """GitHub come risponde davvero (e come il finto comune): ogni lettura dello spazio ha la sua impronta, leggibile dalla pagina; a chi la rimanda, se niente è
    cambiato, 304 senza contenuto. In più segna ogni lettura nella storia. rotto[0] vero: la domanda «è cambiato?» cade per strada (come una risposta che il
    browser non lascia leggere); impronte falso: risponde senza impronta. Il resto lo fa il finto GitHub comune"""
    async def f(route):
        req = route.request; m = re.search(r'/gists/([^/?]+)$', req.url)
        if req.method == 'PATCH': c['scritte'] += 1
        if req.method != 'GET' or not m or m.group(1) not in G: return await route.fallback()
        gid = m.group(1); et = impronta(gid); chiede = req.headers.get('if-none-match'); H = {'Content-Type': 'application/json; charset=utf-8'}
        if impronte: H.update({'ETag': et, 'Access-Control-Expose-Headers': 'ETag'})
        if chiede and rotto and rotto[0]: c['storia'].append('X'); return await route.abort('failed')
        if chiede and impronte and chiede == et: c['storia'].append('3'); return await route.fulfill(status=304, headers=H, body='')
        corpo = json.dumps({'id': gid, 'files': {k: {'content': v['content'], 'truncated': False} for k, v in G[gid].items()}})
        c['storia'].append('F' if chiede else 'P'); c['byte'] += len(corpo); await route.fulfill(status=200, headers=H, body=corpo)
    return f
def da(c, k): return ''.join(c['storia'][k:])
def piene(x): return x.count('P') + x.count('F')
def quando(s, c): return f'dopo {s} secondi' if c else 'dopo 6 secondi non si vede ancora'
async def controlla(P, n=1, pausa=120):
    for _ in range(n): await P.evaluate("() => FM.sync()"); await P.wait_for_timeout(pausa)
async def apre_e_vede(P, testo):
    """apre i Messaggi e dice dopo quanti secondi il messaggio è sullo schermo (si aspetta al più 6 secondi: il controllo a tempo arriva dopo 20)"""
    t0 = time.time(); await chat(P)
    while not await P.evaluate(VEDE, testo) and time.time() - t0 < 6: await P.wait_for_timeout(200)
    return round(time.time() - t0, 1), await P.evaluate(VEDE, testo)
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); A, eA = await persona(b, R, 'a'); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, A, B, C, R)

        # 1. app personale: A è su un'altra pagina e ha appena fatto il suo controllo; B scrive; A apre i Messaggi
        await altrove(A); await controlla(A, 1, 300); await manda(B, 'Arrivo tra dieci minuti')
        s, c = await apre_e_vede(A, 'dieci minuti'); atteso(c and s < 3, "app personale: aprendo i Messaggi l'ultimo arrivato si vede subito: " + quando(s, c))
        # e ogni volta che si riaprono, anche subito dopo esserne usciti
        await altrove(A); await manda(B, 'Anzi tra un quarto d\'ora')
        s, c = await apre_e_vede(A, 'un quarto'); atteso(c and s < 3, 'riaprendoli subito dopo, lo stesso: ' + quando(s, c))
        # 2. nell'app di Marco era già così: resta così
        await altrove(R); await controlla(R, 1, 300); await manda(B, 'Porto io il vino')
        s, c = await apre_e_vede(R, 'il vino'); atteso(c and s < 3, 'app di Marco: subito, come prima: ' + quando(s, c))

        # 3. controlli leggeri. C non ha mai aperto la chat e resta su Oggi (niente segni di lettura né pagine contate da mandare); GitHub risponde con l'impronta
        await controlla(C, 2, 200); cC = conto(); rotto = [False]; await C.route('https://api.github.com/gists/*', github_vero(cC, rotto))
        await controlla(C); peso = cC['byte']; quanti = await C.evaluate("() => FM.messaggi().length"); k = len(cC['storia']); await controlla(C, 3)
        atteso(set(da(cC, k)) == {'3'} and len(da(cC, k)) >= 3 and cC['byte'] == peso, f"niente di nuovo: tre controlli, tre «non è cambiato niente», nessun contenuto scaricato: {da(cC, k)}, {cC['byte'] - peso} byte")
        st = await C.evaluate("() => [FM.stato.fase, FM.stato.err, FM.messaggi().length, Object.keys(FM.tutti()).sort().join('')]"); atteso(st == ['ok', '', quanti, 'abr'] and quanti >= 3, f"e l'app resta a posto, con i messaggi e le persone di prima: {st}")
        atteso(cC['scritte'] == 0, f"senza niente da dire non si scrive niente: {cC['scritte']} scritture")
        # un altro scrive: il controllo dopo scarica tutto e il messaggio c'è
        k = len(cC['storia']); await manda(B, 'Chi viene a prendermi?'); await controlla(C, 1, 250)
        atteso(da(cC, k).count('F') == 1 and piene(da(cC, k)) == 1 and await C.evaluate(HA, 'prendermi'), f"scrive un altro: il controllo dopo scarica tutto e il messaggio arriva: {da(cC, k)}")
        k = len(cC['storia']); await controlla(C, 2); atteso(set(da(cC, k)) == {'3'} and len(da(cC, k)) >= 2, f"poi di nuovo leggeri: {da(cC, k)}")
        # scrivo io: una scrittura; lo spazio è cambiato, quindi dopo c'è una lettura piena, una sola, e poi di nuovo leggere
        k = len(cC['storia']); await manda(C, 'Vengo io'); await C.wait_for_timeout(1000); await controlla(C, 2)
        atteso(cC['scritte'] == 1 and piene(da(cC, k)) == 1 and da(cC, k).endswith('3'), f"scrivo io: una scrittura e, dopo, una sola lettura piena: {cC['scritte']} scritture, {da(cC, k)}")
        await allinea(B); atteso(await B.evaluate(HA, 'Vengo io'), 'e il mio messaggio arriva agli altri')
        # tutto quello che cambia nello spazio arriva, non solo i messaggi nuovi: uno tolto sparisce, un nome cambiato si vede
        await B.evaluate("() => { FM.eliminaMsg(FM.messaggi().find(m => m.x.includes('prendermi')).id); return FM.sync(); }"); await B.wait_for_timeout(200)
        await R.evaluate("() => { FM.impostaNome('b', 'Benedetta'); return FM.sync(); }"); await R.wait_for_timeout(300); await controlla(C, 1, 250)
        tolto = not await C.evaluate(HA, 'prendermi'); nomeB = await C.evaluate("() => FM.nome('b')"); atteso(tolto and nomeB == 'Benedetta', f"un messaggio tolto e un nome cambiato arrivano: tolto {tolto}, nome {nomeB}")

        # 4. ogni trenta «niente di nuovo» di fila si rilegge tutto comunque
        await controlla(C, 2, 200); k = len(cC['storia']); await C.evaluate("async () => { for (let i = 0; i < 31; i++) await FM.sync(); }"); x = da(cC, k)[:31]
        atteso(len(x) == 31 and x.count('P') == 1 and x.count('3') == 30, f"trentun controlli senza novità: trenta leggeri e uno pieno: {x}")

        # 5. la domanda «è cambiato?» non passa: si scarica tutto come prima, e non si resta fermi
        await C.wait_for_timeout(900); await controlla(C); rotto[0] = True; await manda(B, 'Sono arrivata'); k = len(cC['storia']); await controlla(C, 2, 250); x = da(cC, k)
        st = await C.evaluate("() => [FM.stato.fase, FM.stato.err]"); atteso(st == ['ok', ''] and await C.evaluate(HA, 'Sono arrivata'), f"se la domanda cade, l'app resta sincronizzata e i messaggi arrivano: {st}")
        atteso(x.count('X') >= 2 and x.count('X') == x.count('P') and set(x) == {'X', 'P'}, f"ogni volta ci prova e poi scarica tutto: {x}")
        rotto[0] = False; k = len(cC['storia']); await controlla(C, 2); atteso('3' in da(cC, k), f"quando la domanda torna a passare, i controlli tornano leggeri: {da(cC, k)}")
        # senza rete davvero: l'errore è quello di sempre, e quando torna si riparte
        await stacca(C); await controlla(C, 1, 300); st = await C.evaluate("() => [FM.stato.fase, FM.stato.err]"); atteso(st == ['errore', 'manca la rete'], f"senza rete lo dice come prima: {st}")
        await riattacca(C); await controlla(C, 1, 300); st = await C.evaluate("() => FM.stato.fase"); atteso(st == 'ok', f"e quando torna riparte: {st}")

        # 6. app riaperta: la prima lettura è piena e senza domanda (la copia sta solo in memoria), poi leggera
        k = len(cC['storia']); await C.reload(); await C.wait_for_timeout(1800); await C.evaluate(TOGLI); x = da(cC, k)
        atteso(x[:1] == 'P', f"riaperta l'app, la prima lettura è piena e senza domanda: {x}"); await controlla(C, 4, 300) # l'app, riaperta, scrive una volta i suoi conti d'uso: poi è ferma
        atteso(da(cC, k)[-2:] == '33' and await C.evaluate(HA, 'Sono arrivata'), f"e poi leggera, con i messaggi al loro posto: {da(cC, k)}")

        # 6b. una pagina che si rifà da capo a ogni sincronizzazione (non dovrebbe: ma un errore lì non deve diventare una raffica di richieste a GitHub)
        k = len(cC['storia']); await C.evaluate("() => { window._rifa = () => { if (window._rifatta) window._rifatta.remove(); const d = window._rifatta = document.createElement('div'); document.body.appendChild(d); FM.ui.messaggi(d); }; addEventListener('fm-sync', window._rifa); return FM.sync(); }"); await C.wait_for_timeout(2500)
        raffica = len(da(cC, k)); await C.evaluate("() => { removeEventListener('fm-sync', window._rifa); FM.chiudiChat(); window._rifatta.remove(); }"); atteso(raffica <= 3, f"la chat ridisegnata da capo a ogni sincronizzazione non fa partire controlli a catena: {raffica} letture in due secondi e mezzo")

        # 7. GitHub senza impronta (o con un'impronta che la pagina non riesce a leggere): dopo l'ultima che aveva, nessuna domanda, tutto come prima
        await altrove(B); await B.wait_for_timeout(900); await controlla(B, 2, 200); cB = conto(); await B.route('https://api.github.com/gists/*', github_vero(cB, impronte=False)); await controlla(B, 3)
        x = da(cB, 0); atteso(x[:1] in ('P', 'F') and set(x[1:]) == {'P'} and len(x) >= 3, f"senza impronta: tre controlli, tre letture piene, e dopo la prima nessuna domanda: {x}")

        # 8. a chat aperta, nell'app di Marco: i controlli senza novità sono leggeri e il messaggio nuovo si vede
        cR = conto(); await R.route('https://api.github.com/gists/*', github_vero(cR)); await chat(R); await R.wait_for_timeout(1300); await controlla(R, 3, 200)
        atteso(da(cR, 0).endswith('3'), f"a chat aperta, senza novità, il controllo è leggero: {da(cR, 0)}")
        await manda(B, 'Ultimo della sera'); k = len(cR['storia']); await controlla(R, 1, 400); atteso(await R.evaluate(VEDE, 'Ultimo della sera') and piene(da(cR, k)) >= 1, f"e il messaggio nuovo si vede: {da(cR, k)}")
        # 9. il segno «letto» costa una scrittura, e ogni scrittura cambia lo spazio per tutti (a ognuno il controllo dopo torna pieno) e pesa sul tetto di
        #    scritture dell'unico account di famiglia. Parte insieme al controllo dell'apertura; a chat aperta il primo parte subito, poi al più uno ogni
        #    trenta secondi (prima ogni otto); quello che manca parte uscendo dalla chat o mettendo via l'app
        PATCH = lambda lista: (lambda q: lista.append(time.time()) if q.method == 'PATCH' else None)
        sB = []; B.on('request', PATCH(sB)); await chat(B); await B.wait_for_timeout(1500)
        atteso(len(sB) == 1 and await B.evaluate("() => FM.nonLetti()") == 0, f"aprendo la chat con pochi messaggi nuovi: letti, e una scrittura sola: {len(sB)}")
        L = await B.evaluate("() => FM.mio().lett.tutti"); await allinea(R); atteso(await R.evaluate("t => FM.tutti().b.lett.tutti === t", L), 'e chi ha scritto lo sa subito')
        await manda(R, 'Buonanotte a tutti'); await controlla(B, 1, 1500); L = await B.evaluate("() => FM.mio().lett.tutti"); await allinea(R)
        q = await R.evaluate("([t, x]) => [FM.tutti().b.lett.tutti === t, FM.messaggi().find(m => m.x === x).t <= t]", [L, 'Buonanotte a tutti'])
        atteso(q == [True, True] and len(sB) == 2, f"a chat aperta, il messaggio che arriva e si legge è segnato subito: letto {q[1]}, arrivato a chi ha scritto {q[0]}, scritture {len(sB)}")
        await altrove(B); await B.wait_for_timeout(700)
        # tanti messaggi nuovi letti di fila, ad app appena riaperta (così nessun segno è partito da poco: il turno si conta dall'ultimo)
        await A.reload(); await A.wait_for_timeout(1800); await A.evaluate(TOGLI); await altrove(A); await manda(R, *[f'Riga numero {i:02d} per riempire la pagina' for i in range(60)]); await allinea(A); await A.wait_for_timeout(900)
        sA = []; A.on('request', PATCH(sA)); t0 = time.time(); await chat(A)
        for _ in range(12): await A.evaluate("() => { document.scrollingElement.scrollTop += 300; }"); await A.wait_for_timeout(900)
        tempi = [round(x - t0, 1) for x in sA]; atteso(len(sA) == 2 and tempi[-1] < 3, f"dodici secondi a leggere messaggi nuovi: due scritture subito (l'apertura e il primo segno), e poi basta: {tempi}")
        L = await A.evaluate("() => FM.mio().lett.tutti"); await allinea(R); atteso(await R.evaluate(NON_SA, L), 'quello che si è letto dopo aspetta (non una scrittura a ogni schermata)')
        # i controlli a tempo (ogni venti secondi a chat aperta, ogni minuto dappertutto) non lo fanno partire prima del suo turno: fino al 26/12/2026 il primo
        # controllo che passava se lo portava via, e a chat aperta le scritture erano tre al minuto a testa, non due
        k = len(sA); await controlla(A, 2, 200); await allinea(R)
        atteso(len(sA) == k and await R.evaluate(NON_SA, L), f"un controllo a tempo non fa partire il segno che aspetta: {len(sA) - k} scritture")
        while len(sA) == k and time.time() - sA[-1] < 36: await A.wait_for_timeout(500)
        passo = round(sA[-1] - sA[-2], 1) if len(sA) == k + 1 and k else 0; await A.wait_for_timeout(300); await allinea(R)
        atteso(28 <= passo <= 36 and await R.evaluate(SA, L), f"parte al suo turno, trenta secondi dopo il precedente (in mezzo è passato anche il controllo dei venti secondi): dopo {passo} secondi, scritture {len(sA) - k}, tempi {[round(x - t0, 1) for x in sA]}")
        # quello che scrivo io porta con sé anche il segno che aspetta: una scrittura sola
        await A.evaluate(SCORRI, -1); await manda(R, 'Chi apparecchia?'); await controlla(A, 1, 300); letto = await finche(A, LETTO, 'Chi apparecchia?'); k = len(sA); L = await A.evaluate("() => FM.mio().lett.tutti")
        await manda(A, 'Apparecchio io'); await allinea(R); q = await R.evaluate("([t, y]) => [FM.tutti().a.lett.tutti === t, FM.messaggi().some(m => m.x === y)]", [L, 'Apparecchio io'])
        atteso(letto and q == [True, True] and len(sA) == k + 1, f"scrivo mentre un segno aspetta: viaggia col mio messaggio, una scrittura sola: letto {letto}, arrivato {q[0]}, messaggio {q[1]}, scritture {len(sA) - k}")
        # e uscendo dalla chat il segno che aspetta parte subito
        await manda(R, 'Allora a dopo'); await controlla(A, 1, 300); letto = await finche(A, LETTO, 'Allora a dopo'); k = len(sA); L = await A.evaluate("() => FM.mio().lett.tutti"); await controlla(A, 1, 300); await allinea(R)
        atteso(letto and len(sA) == k and await R.evaluate(NON_SA, L), f"letto un altro messaggio, il segno aspetta di nuovo: letto {letto}, scritture {len(sA) - k}")
        await altrove(A); await A.wait_for_timeout(500); await allinea(R); atteso(len(sA) == k + 1 and await R.evaluate(SA, L), f"uscendo dalla chat parte subito, con una scrittura: {len(sA) - k}")
        # la scrittura del segno cade per strada (rete persa a metà): non resta fermo ad aspettare un turno che non c'è più, parte col primo controllo che riesce
        await chat(A); await A.wait_for_timeout(900); await A.evaluate(SCORRI, -1); await manda(R, 'Buon appetito'); await controlla(A, 1, 300); letto = await finche(A, LETTO, 'Buon appetito'); L = await A.evaluate("() => FM.mio().lett.tutti")
        await allinea(R); aspettava = await R.evaluate(NON_SA, L); await A.route('https://api.github.com/gists/*', lambda r: r.abort('failed') if r.request.method == 'PATCH' else r.fallback())
        k = len(sA); await A.evaluate("() => FM.chiudiChat()"); await A.wait_for_timeout(500); caduta = len(sA) - k; st = await A.evaluate("() => FM.stato.fase"); await A.unroute('https://api.github.com/gists/*')
        k = len(sA); await controlla(A, 1, 500); await allinea(R)
        atteso(letto and aspettava and caduta == 1 and st == 'errore' and len(sA) == k + 1 and await R.evaluate(SA, L), f"la scrittura del segno cade: riparte col controllo dopo: letto {letto}, aspettava {aspettava}, cadute {caduta} ({st}), scritture dopo {len(sA) - k}")
        print('storie · C', da(cC, 0), '· B', da(cB, 0), '· R', da(cR, 0)); print('errori', eR, eA, eB, eC); await b.close()
asyncio.run(main())
