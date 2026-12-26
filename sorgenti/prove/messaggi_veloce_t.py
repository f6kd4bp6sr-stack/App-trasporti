import os, time, hashlib
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
"""Messaggi più svelti e più leggeri (26/12/2026).
Aprendo i Messaggi nell'app personale l'ultimo arrivato si vede subito (prima anche venti secondi dopo: si aspettava il controllo a tempo).
I controlli chiedono a GitHub «è cambiato qualcosa?»: rimandano l'impronta (ETag) dell'ultima risposta; se niente è cambiato arriva un 304 senza
contenuto e vale la copia in memoria, se qualcosa è cambiato arriva tutto, come prima. Ogni trenta «niente di nuovo» di fila si rilegge tutto
comunque; se la domanda non passa si scarica tutto, come prima; con un GitHub senza impronta (il finto delle altre prove) non cambia niente.
Una famiglia inventata, GitHub finto, nessuna rete vera. I conti guardano la storia delle letture (P piena senza domanda, 3 «non è cambiato niente»,
F domanda con risposta piena, X domanda caduta), così un controllo a tempo capitato in mezzo non li sposta."""
VEDE = "x => [...document.querySelectorAll('.thread .msg')].some(e => e.innerText.includes(x))"
HA = "x => FM.messaggi().some(m => m.x.includes(x))"
def conto(): return {'storia': [], 'byte': 0, 'scritte': 0}
def impronta(gid): return 'W/"' + hashlib.sha256(json.dumps(G[gid], sort_keys=True).encode()).hexdigest() + '"'
def github_vero(c, rotto=None, impronte=True):
    """GitHub come risponde davvero: ogni lettura dello spazio ha la sua impronta, leggibile dalla pagina; a chi la rimanda, se niente è cambiato, 304 senza contenuto.
    rotto[0] vero: la domanda «è cambiato?» cade per strada (come una risposta che il browser non lascia leggere). Il resto lo fa il finto GitHub comune"""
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
        await controlla(C); atteso(da(cC, 0)[:1] == 'P', f"la prima lettura con l'impronta è piena e senza domanda: {da(cC, 0)}")
        peso = cC['byte']; quanti = await C.evaluate("() => FM.messaggi().length"); k = len(cC['storia']); await controlla(C, 3)
        atteso(set(da(cC, k)) == {'3'} and len(da(cC, k)) >= 3 and cC['byte'] == peso, f"niente di nuovo: tre controlli, tre «non è cambiato niente», nessun contenuto scaricato (la lettura piena pesa {peso} byte): {da(cC, k)}, {cC['byte']} byte")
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
        k = len(cC['storia']); await C.evaluate("() => { window._rifa = () => { const d = document.createElement('div'); document.body.appendChild(d); FM.ui.messaggi(d); setTimeout(() => d.remove(), 0); }; addEventListener('fm-sync', window._rifa); return FM.sync(); }"); await C.wait_for_timeout(2500)
        raffica = len(da(cC, k)); await C.evaluate("() => { removeEventListener('fm-sync', window._rifa); FM.chiudiChat(); }"); atteso(raffica <= 3, f"la chat ridisegnata da capo a ogni sincronizzazione non fa partire controlli a catena: {raffica} letture in due secondi e mezzo")

        # 7. GitHub senza impronta (il finto di tutte le altre prove): nessuna domanda, tutto come prima
        await altrove(B); await B.wait_for_timeout(900); await controlla(B, 2, 200); cB = conto(); await B.route('https://api.github.com/gists/*', github_vero(cB, impronte=False)); await controlla(B, 3)
        atteso(set(da(cB, 0)) == {'P'} and len(da(cB, 0)) >= 3, f"senza impronta: tre controlli, tre letture piene, nessuna domanda: {da(cB, 0)}")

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
        # tanti messaggi nuovi letti di fila
        await altrove(A); await manda(R, *[f'Riga numero {i:02d} per riempire la pagina' for i in range(60)]); await allinea(A); await A.wait_for_timeout(900)
        sA = []; A.on('request', PATCH(sA)); t0 = time.time(); await chat(A)
        for _ in range(12): await A.evaluate("() => { document.scrollingElement.scrollTop += 300; }"); await A.wait_for_timeout(900)
        tempi = [round(x - t0, 1) for x in sA]; atteso(1 <= len(sA) <= 2 and tempi[-1] < 3, f"dodici secondi a leggere messaggi nuovi: al più due scritture, subito, e poi basta: {tempi}")
        L = await A.evaluate("() => FM.mio().lett.tutti"); await allinea(R); atteso(await R.evaluate("t => (FM.tutti().a.lett || {}).tutti !== t", L), 'quello che si è letto dopo aspetta (non una scrittura a ogni schermata)')
        k = len(sA); await altrove(A); await A.wait_for_timeout(500); await allinea(R); atteso(len(sA) == k + 1 and await R.evaluate("t => FM.tutti().a.lett.tutti === t", L), f"uscendo dalla chat parte subito, con una scrittura: {len(sA) - k}")
        print('storie · C', da(cC, 0), '· B', da(cB, 0), '· R', da(cR, 0)); print('errori', eR, eA, eB, eC); await b.close()
asyncio.run(main())
