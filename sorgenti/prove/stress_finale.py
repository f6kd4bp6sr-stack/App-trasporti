import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # la prova usa la chat: Regia dà il modulo «Messaggi»
import asyncio, random, time, re, json
"""Stress test finale di Family (23/12/2026), alla vigilia della consegna. Non è tra le prove di ogni pubblicazione (dura qualche minuto):
    sh sorgenti/prove/tutte.sh stress_finale
Sette telefoni insieme (Regia e i sei ingressi) su un GitHub finto che fa come quello vero nei giorni peggiori: lento, ogni tanto in errore,
una volta chiede una pausa. Intanto tutti scrivono, correggono, cancellano, reagiscono, propongono cene, votano; i telefoni perdono la rete e la
ritrovano, uno viene richiuso un attimo dopo aver scritto, uno ha la memoria piena. Alla fine tutti e sette devono vedere le stesse cose, senza
un messaggio perso, doppio o tornato dopo essere stato cancellato. Poi il carico: più messaggi di quanti ne tiene un telefono, la chat lunga,
il giro di tutte le pagine ripetuto (memoria che non cresce), e i mezzi di tutta la città sulla mappa per mezzo minuto.
Il risultato sono i controlli (FALLITO se uno non vale) e le misure stampate alla fine (RAPPORTO)."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta,.foglio').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
RND = random.Random(20261224)
RAPPORTO = []
def nota(t): RAPPORTO.append(t); print('·', t, flush=True)
# ---------- GitHub nei giorni peggiori ----------
CAOS = {'lat': (0, 0), 'p5': 0.0, 'pausa': set(), 'n': 0, 'err': 0, 'copione': {}} # copione: per un telefono, quali delle prossime richieste falliscono (True) e quali no
async def gh_caos(route, k):
    CAOS['n'] += 1
    a, b = CAOS['lat']
    if b: await asyncio.sleep(RND.uniform(a, b) / 1000)
    try:
        if CAOS['copione'].get(k):
            if CAOS['copione'][k].pop(0): CAOS['err'] += 1; return await route.fulfill(status=502, body='errore del server')
        if k in CAOS['pausa']:
            CAOS['pausa'].discard(k); CAOS['err'] += 1
            return await route.fulfill(status=403, headers={'access-control-expose-headers': 'retry-after', 'retry-after': '2'}, json={'message': 'You have exceeded a secondary rate limit'})
        if RND.random() < CAOS['p5']:
            CAOS['err'] += 1; return await route.fulfill(status=RND.choice([500, 502, 503]), body='errore del server')
        req = route.request; m = re.search(r'/gists/([^/?]+)$', req.url)
        if req.method == 'GET' and m and m.group(1) in G and any(len(v.get('content', '')) > MEGA for v in G[m.group(1)].values()): # come GitHub vero: oltre 1 MB il contenuto arriva tagliato, il resto da raw_url
            CAOS['tagli'] = CAOS.get('tagli', 0) + 1; g = m.group(1)
            return await route.fulfill(json={'id': g, 'files': {f: ({'content': v['content'][:2000], 'truncated': True, 'raw_url': 'https://gist.githubusercontent.com/raw/%s/%s' % (g, f)} if len(v['content']) > MEGA else {'content': v['content'], 'truncated': False}) for f, v in G[g].items()}})
        await gh(route)
    except Exception: pass # la pagina è stata richiusa o è senza rete mentre la risposta arrivava
MEGA = 1_000_000
async def raw(route):
    m = re.search(r'/raw/([^/]+)/([^/?]+)', route.request.url); CAOS['raw'] = CAOS.get('raw', 0) + 1
    try:
        if m and m.group(1) in G and m.group(2) in G[m.group(1)]: return await route.fulfill(status=200, content_type='text/plain; charset=utf-8', body=G[m.group(1)][m.group(2)]['content'])
        await route.fulfill(status=404, body='')
    except Exception: pass
# ---------- che cosa vede ogni telefono ----------
DIG = """(()=>{const T=Object.assign({},FM.tutti(),{[FM.io()]:FM.mio()}),o={};
 for(const k of Object.keys(T).sort()){const d=T[k]||{};o[k]={m:(d.msgs||[]).map(m=>[m.id,m.x]),r:Object.entries(d.reaz||{}).filter(([,v])=>v&&v.e).map(([i,v])=>[i,v.e]).sort(),
  v:Object.entries(d.voti||{}).filter(([,v])=>v&&v.i>=0).map(([i,v])=>[i,v.i]).sort(),c:(d.cene||[]).map(c=>[c.id,c.q]).sort(),rs:Object.entries(d.rsvp||{}).map(([i,v])=>[i,v.s,v.p]).sort()}}
 return JSON.stringify(o)})()"""
MSG = "FM.messaggi().map(m=>[m.da,m.id,m.x])"
SYNC = "(async()=>{try{await FM.sync();return FM.stato.fase}catch(e){return 'errore: '+e.message}})()"
PEZZI = ['ciao', 'arrivo tra 10 minuti', 'chi passa a prendere il pane?', 'ok 👍', 'ahah 😂😂', 'stasera alle 20 da noi', 'ricordati le chiavi', 'buon Natale a tutti 🎄✨', 'treno in ritardo…',
         "l'ho detto io: \"mai più\"", 'a capo\nsu due righe\ne tre', '<b>grassetto?</b> <img src=x onerror=alert(1)>', '</script><script>window.rotto=1</script>', '{"json":[1,2,3]} \\ barra', 'èéàùìò ÇÑß 你好 مرحبا 🇮🇹',
         '   spazi attorno   ', '👨‍👩‍👧‍👦 famiglia', 'https://www.gtt.to.it/cms/percorari/urbano?x=1&y=2#z', "DROP TABLE messaggi;--", '🙂' * 40]
def testo():
    x = RND.random()
    if x < 0.06: return 'lungo ' + ''.join(RND.choice('abcdefghi lmnopqrstuvz àèìòù 😀\n') for _ in range(RND.randint(1500, 2600)))
    if x < 0.09: return '   \n  ' # solo spazi: non è un messaggio
    return RND.choice(PEZZI) + ' #' + str(RND.randint(0, 99999))
async def finche(p, js, ms=4000):
    try: await p.wait_for_function(js, timeout=ms); return True
    except Exception: return False
async def memoria(X):
    """memoria usata dalla pagina, misurata davvero: prima si fa pulizia (altrimenti il numero dipende da quando il browser decide di farla)"""
    c = await X.context.new_cdp_session(X)
    try: await c.send('HeapProfiler.collectGarbage'); await c.send('HeapProfiler.collectGarbage'); return (await c.send('Runtime.getHeapUsage'))['usedSize']
    finally: await c.detach()
async def rientra(X):
    """se l'app ripropone il benvenuto (memoria del telefono svuotata ma collegamento salvo), lo si attraversa come farebbe la persona: dice quali passi ha mostrato"""
    visti = []
    for sel, nome in (('[data-a=b]', 'installa'), ('[data-a=ok]', 'benvenuto e consenso'), ('[data-a=annulla]', '«Collegati alla famiglia» con «Annulla, resto collegato»')):
        if await X.locator(sel).count() and await X.locator(sel).first.is_visible(): await X.click(sel); await X.wait_for_timeout(500); visti.append(nome)
    await X.evaluate("typeof pagina!=='undefined'&&pagina==='guida'&&apri('casa')"); await X.wait_for_timeout(300)
    return visti
async def main():
    global ctx
    ctx = ctx3
    t_inizio = time.time()
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=['--js-flags=--expose-gc', '--enable-precise-memory-info'])
        R, eR = await ctx3(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        app = {'r': R}; err = {'r': eR}
        for k in 'abcdef': app[k], err[k] = await entra(b, R, k); await app[k].evaluate(VIA)
        for k, X in app.items(): await X.context.route('https://api.github.com/**', lambda route, request, k=k: gh_caos(route, k)); await X.context.route('https://gist.githubusercontent.com/**', raw)
        chi = list(app)
        async def su_tutti(js): return dict(zip(chi, await asyncio.gather(*[app[k].evaluate(js) for k in chi])))
        async def converge(massimo=60):
            """sincronizza tutti finché i sette telefoni vedono le stesse cose (e nessuno è in errore); dice quanto ci ha messo"""
            t0 = time.time(); d = {}
            while time.time() - t0 < massimo:
                fasi = await su_tutti(SYNC); await R.wait_for_timeout(700); d = await su_tutti(DIG)
                if len(set(d.values())) == 1 and all(f == 'ok' for f in fasi.values()): return True, time.time() - t0, d, fasi
            return False, time.time() - t0, d, fasi
        ok, s, d, fasi = await converge(); atteso(ok, f'partenza: i sette telefoni sono allineati ({fasi})')
        # ---------- il modello: che cosa deve restare, scritto da chi ----------
        MIEI = "FM.messaggi().filter(m=>m.da===FM.io()).map(m=>[m.id,m.x])"
        modello = {k: dict(await app[k].evaluate(MIEI)) for k in chi}; cene = []; sondaggi = []; conta = {'scritti': 0, 'corretti': 0, 'cancellati': 0, 'reazioni': 0, 'cene': 0, 'risposte': 0, 'sondaggi': 0, 'voti': 0, 'senzarete': 0, 'vuoti': 0}
        async def ultimo(X): return await X.evaluate("(m=>m?[m.id,m.x]:null)(FM.mio().msgs.slice(-1)[0])")
        async def scrivi(k, t):
            X = app[k]; prima = await ultimo(X); await X.evaluate("t=>FM.invia(t)", t); dopo = await ultimo(X)
            if dopo and (not prima or dopo[0] != prima[0]): modello[k][dopo[0]] = dopo[1]; conta['scritti'] += 1
            else: conta['vuoti'] += 1
        fuori = set()
        async def azione(k):
            X = app[k]; x = RND.random(); miei = list(modello[k]); tutti_i = [(a, i) for a in chi for i in modello[a]]
            if x < 0.50: await scrivi(k, testo())
            elif x < 0.60 and tutti_i: a, i = RND.choice(tutti_i); await X.evaluate("([i,e])=>FM.reagisci(i,e)", [i, RND.choice(['❤️', '👍', '😂', '😮', '🙏', '✅'])]); conta['reazioni'] += 1
            elif x < 0.68 and miei:
                i = RND.choice(miei); await X.evaluate("([i,t])=>FM.modificaMsg(i,t)", [i, 'corretto: ' + RND.choice(PEZZI)]); v = await X.evaluate("i=>(FM.mio().msgs.find(m=>m.id===i)||{}).x", i)
                if v is not None and v != modello[k][i]: modello[k][i] = v; conta['corretti'] += 1
            elif x < 0.74 and miei: i = RND.choice(miei); await X.evaluate("i=>FM.eliminaMsg(i)", i); del modello[k][i]; conta['cancellati'] += 1
            elif x < 0.79:
                q = (datetime.datetime.now() + datetime.timedelta(days=RND.randint(1, 20), hours=RND.randint(0, 5))).strftime('%Y-%m-%dT%H:%M'); prima = await ultimo(X)
                ev = await X.evaluate("q=>{const e=FM.proponi({k:'cena',q,d:'da noi',n:'porto il dolce'});return e&&e.id}", q); dopo = await ultimo(X)
                if ev and dopo and (not prima or dopo[0] != prima[0]): cene.append((k, ev)); modello[k][dopo[0]] = dopo[1]; conta['cene'] += 1
            elif x < 0.86 and cene: a, c = RND.choice(cene); await X.evaluate("([c,s])=>FM.rispondiCena(c,s,'il vino')", [c, RND.choice(['si', 'no', 'forse'])]); conta['risposte'] += 1
            elif x < 0.90:
                prima = await ultimo(X); fatto = await X.evaluate("n=>FM.sondaggio('Che film '+n+'?',['Uno','Due','Tre'])", RND.randint(0, 999)); dopo = await ultimo(X)
                if fatto and dopo and (not prima or dopo[0] != prima[0]): sondaggi.append(dopo[0]); modello[k][dopo[0]] = dopo[1]; conta['sondaggi'] += 1
            elif x < 0.95 and sondaggi: await X.evaluate("([i,n])=>FM.vota(i,n)", [RND.choice(sondaggi), RND.randint(0, 2)]); conta['voti'] += 1
            elif k != 'r': # la rete va e viene (Regia resta collegata)
                if k in fuori: fuori.discard(k); await X.context.set_offline(False)
                else: fuori.add(k); await X.context.set_offline(True); conta['senzarete'] += 1
        async def controlla(nome):
            for k in list(fuori): fuori.discard(k); await app[k].context.set_offline(False)
            ok, s, d, fasi = await converge(90); attesi = sorted([a, i, x] for a in chi for i, x in modello[a].items())
            visti = await su_tutti(MSG); sbagli = []
            for k in chi:
                v = sorted(visti[k]); ids = [m[1] for m in v]
                if v != attesi:
                    manca = [m for m in attesi if m not in v]; troppi = [m for m in v if m not in attesi]
                    sbagli.append(f"{k}: {len(manca)} mancanti o diversi {str(manca[:2])[:160]}, {len(troppi)} in più {str(troppi[:2])[:160]}")
                if len(ids) != len(set(ids)): sbagli.append(f'{k}: messaggi doppi')
            atteso(ok, f'{nome}: i sette telefoni tornano a vedere le stesse cose ({s:.0f} s; fasi {fasi}; viste diverse: {len(set(d.values()))})')
            atteso(not sbagli, f'{nome}: su ogni telefono ci sono tutti e soli i {len(attesi)} messaggi rimasti, col testo giusto: {sbagli[:3]}')
            rotti = await su_tutti("!!window.rotto"); atteso(not any(rotti.values()), f'{nome}: un testo che sembra codice resta testo ({rotti})')
            e = {k: v[:2] for k, v in err.items() if v}; atteso(not e, f'{nome}: nessun errore nelle pagine: {e}')
            return s, len(attesi)
        # ---------- A. una giornata fitta: 40 giri in cui ognuno dei sette fa qualcosa, con la rete di tutti i giorni ----------
        CAOS['lat'] = (40, 250); t0 = time.time()
        for giro in range(40):
            await asyncio.gather(*[azione(k) for k in chi]); await R.wait_for_timeout(RND.randint(150, 500))
        s, n = await controlla('A. giornata fitta')
        nota(f"A. giornata fitta, 7 telefoni: {conta['scritti']} messaggi scritti, {conta['corretti']} corretti, {conta['cancellati']} cancellati, {conta['reazioni']} reazioni, {conta['cene']} cene con {conta['risposte']} risposte, {conta['sondaggi']} sondaggi con {conta['voti']} voti, {conta['senzarete']} volte senza rete; allineati in {s:.0f} s; {n} messaggi rimasti, nessuno perso")
        # ---------- B. la giornata peggiore: GitHub lento e in errore una volta su quattro, una pausa imposta, un telefono richiuso, uno con la memoria piena ----------
        CAOS['lat'] = (200, 900); CAOS['p5'] = 0.25; e0 = CAOS['err']; n0 = CAOS['n']
        for giro in range(14):
            await asyncio.gather(*[azione(k) for k in chi]); await R.wait_for_timeout(RND.randint(200, 500))
            if giro == 3: # GitHub dice a c «troppe richieste»: per lui si ferma tutto per un minuto, e l'app lo dice
                fuori.discard('c'); await app['c'].context.set_offline(False); CAOS['pausa'].add('c')
                for _ in range(15): # se un aggiornamento era già in corso, la pausa la prende il successivo: si guarda finché l'app non lo dice
                    await app['c'].evaluate(SYNC); pausa_c = await app['c'].evaluate("FM.stato.err||''")
                    if 'pausa' in pausa_c: break
                    await app['c'].wait_for_timeout(300)
            if giro == 5: # d scrive tre righe e l'app viene richiusa subito, prima che partano
                for i in range(3): await scrivi('d', f'scritto e richiuso subito {i}')
                await app['d'].reload(); await app['d'].wait_for_timeout(1500); await app['d'].evaluate(VIA)
            if giro == 7: # e ha la memoria del telefono piena mentre scrive
                E = app['e']; await E.evaluate("window._si=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(String(v).length>60){const e=new Error('piena');e.name='QuotaExceededError';throw e}return window._si.call(this,k,v)};0")
                await scrivi('e', 'scritto con la memoria piena'); await E.wait_for_timeout(300); await E.evaluate(SYNC); await E.evaluate("Storage.prototype.setItem=window._si;0")
            if giro == 10: # iOS svuota la memoria dell'app di a (succede, se il telefono è a corto di spazio): resta solo la seconda copia del collegamento
                A = app['a']; fuori.discard('a'); await A.context.set_offline(False)
                for _ in range(8):
                    if await A.evaluate(SYNC) == 'ok': break
                    await A.wait_for_timeout(500)
                svuotata = await A.evaluate("(()=>{const n=Object.keys(localStorage).length;localStorage.clear();return n})()"); await A.reload(); await A.wait_for_timeout(2500); await A.evaluate(VIA)
                collegato = await A.evaluate("!!FM.cfg()&&FM.io()==='a'"); passi = await rientra(A); dentro_a = await A.evaluate("typeof pagina!=='undefined'&&pagina==='casa'&&document.querySelectorAll('#nav [data-k]').length>0")
        CAOS['p5'] = 0.0; atteso('pausa' in pausa_c, f"a chi GitHub dice «troppe richieste» l'app spiega che aspetta: {pausa_c!r}")
        for k in list(fuori): fuori.discard(k); await app[k].context.set_offline(False)
        await asyncio.gather(*[app[k].reload() for k in chi]); await R.wait_for_timeout(3000); await su_tutti(VIA) # tutti e sette riaprono l'app nello stesso momento
        for k in 'abcdef': await rientra(app[k])
        await app['c'].evaluate("(()=>{const D=Date.now.bind(Date);Date.now=()=>D()+61000})()") # per c è passato il minuto di pausa
        s, n = await controlla('B. giornata peggiore')
        atteso(collegato and dentro_a, f"il telefono a cui è stata svuotata la memoria resta collegato (seconda copia del collegamento) e si rientra nell'app: collegato {collegato}, dentro {dentro_a}")
        if passi: nota(f"B. DA SAPERE: dopo lo svuotamento della memoria l'app resta collegata e non perde niente, ma ripropone il benvenuto ({', '.join(passi)}): chi lo vede deve toccare «Annulla, resto collegato». Non è un errore di dati; è una cosa da sistemare con calma")
        nota(f"B. giornata peggiore: GitHub lento (0,2-0,9 s) con {CAOS['err'] - e0} errori su {CAOS['n'] - n0} richieste, una pausa imposta a un telefono («{pausa_c[:60]}»), un telefono richiuso subito dopo aver scritto, uno con la memoria piena, uno con la memoria svuotata dal sistema ({svuotata} voci), tutti e sette riaperti insieme; riallineati in {s:.0f} s; {n} messaggi, nessuno perso")
        # ---------- C. il carico: più messaggi di quanti un telefono ne tiene (300), tanti lunghi; la chat si apre lo stesso in fretta ----------
        CAOS['lat'] = (40, 250); F = app['f']
        await F.evaluate("for(let i=0;i<320;i++)FM.invia('riga '+i+' '+'x'.repeat(i%7*40))"); await app['a'].evaluate("for(let i=0;i<25;i++)FM.invia('lunga '+i+' '+'parole in fila '.repeat(130))")
        for k in 'fa': modello[k] = dict(await app[k].evaluate(MIEI))
        atteso(len(modello['f']) == 300, f"un telefono tiene i suoi ultimi 300 messaggi: {len(modello['f'])}")
        s, n = await controlla('C. carico')
        pesi = {f: len(v.get('content', '')) for g in G.values() for f, v in g.items()}; grosso = max(pesi.values()); totale = sum(pesi.values())
        atteso(grosso < 900_000, f'nessun file di dati si avvicina al megabyte oltre il quale GitHub lo taglia: il più grande è {grosso // 1024} KB')
        B = app['b']; await B.evaluate("apri('casa')"); await B.wait_for_timeout(300); nuovi = await B.evaluate("FM.nonLetti()"); t0 = await B.evaluate("performance.now()"); await B.evaluate("apri('messaggi')")
        await B.wait_for_function("()=>document.querySelectorAll('.thread .msg').length>=150", timeout=15000); ms = await B.evaluate("performance.now()") - t0
        # chi non la apre da giorni la trova dal primo dei nuovi, anche se sono centinaia; letti quelli, tornano gli ultimi 150
        dopo = await B.evaluate("()=>[...document.querySelectorAll('.thread .nuovi~.msg:not(.me)')].length"); atteso(nuovi > 300 and dopo >= nuovi and ms < 3000, f'la chat con {n} messaggi, {nuovi} mai letti, si apre dal primo di quelli in {ms:.0f} ms, nessuno nascosto: {dopo}')
        await B.evaluate("()=>{apri('casa');FM.mio().lett={tutti:Date.now()}}"); t0 = await B.evaluate("performance.now()"); await B.evaluate("apri('messaggi')"); await B.wait_for_function("()=>document.querySelectorAll('.thread .msg').length>=150", timeout=15000); ms2 = await B.evaluate("performance.now()") - t0
        atteso(await B.evaluate("document.querySelectorAll('.thread .msg').length") == 150 and await B.locator('[data-a=precedenti]').count() == 1 and ms2 < 3000, f'e una volta letti si apre sugli ultimi 150 in {ms2:.0f} ms, col tasto per i precedenti')
        mem = await su_tutti("Object.keys(localStorage).reduce((n,k)=>n+k.length+(localStorage.getItem(k)||'').length,0)")
        atteso(max(mem.values()) < 2_500_000, f'la memoria di Safari usata da ogni app resta lontana dal limite (circa 5 milioni di caratteri): {max(mem.values()) // 1000} mila')
        nota(f"C. carico: {n} messaggi in chat (un telefono oltre il suo tetto di 300), allineati in {s:.0f} s; chat aperta in {ms:.0f} ms con {nuovi} messaggi mai letti, in {ms2:.0f} ms con tutti letti; file di dati più grande {grosso // 1024} KB (GitHub taglia oltre 1024), tutti insieme {totale // 1024} KB; memoria del telefono usata al massimo {max(mem.values()) // 1000} mila caratteri su circa 5000 mila")
        # ---------- C2. il caso peggiore per un file: 300 messaggi tutti lunghi il massimo (2000 caratteri). Se passa il megabyte GitHub lo taglia e va preso intero dall'indirizzo «raw» ----------
        E = app['e']; await E.evaluate("(()=>{const L='abcdefghilmnopqrstuvzàèìòù ABCDEFGHILMNOPQRSTUVZ0123456789.,;:!?';for(let i=0;i<300;i++){let t='m'+i+' ';while(t.length<1999)t+=L[Math.floor(Math.random()*L.length)];FM.invia(t+'x')}})()"); modello['e'] = dict(await E.evaluate(MIEI)); t0 = time.time() # lettere a caso: il testo che si comprime peggio
        s, n = await controlla('C2. file al massimo'); pesi = {f: len(v.get('content', '')) for g in G.values() for f, v in g.items()}; grosso = max(pesi.values())
        mem_e = await E.evaluate("Object.keys(localStorage).reduce((n,k)=>n+k.length+(localStorage.getItem(k)||'').length,0)")
        atteso(len(modello['e']) == 300 and all(len(x) == 2000 for x in modello['e'].values()), 'premessa: 300 messaggi da 2000 caratteri nel telefono di e')
        atteso(grosso <= MEGA or CAOS.get('raw', 0) > 0, f"il file più grande è {grosso // 1024} KB: oltre il megabyte arriva tagliato e i telefoni lo prendono intero dall'altro indirizzo ({CAOS.get('raw', 0)} volte)")
        nota(f"C2. caso peggiore: un telefono con 300 messaggi da 2000 caratteri di lettere a caso (il testo che si comprime peggio): il suo file pesa {grosso // 1024} KB ({'oltre' if grosso > MEGA else 'sotto'} il megabyte a cui GitHub taglia: tagliato {CAOS.get('tagli', 0)} volte, ripreso intero {CAOS.get('raw', 0)} volte); gli altri sei lo vedono tutto; riallineati in {s:.0f} s; memoria del suo telefono {mem_e // 1000} mila caratteri")
        # ---------- D. il giro di tutte le pagine, tante volte: niente errori, niente che esce di lato, la memoria non cresce ----------
        CAOS['lat'] = (0, 0)
        for k in 'ab':
            X = app[k]; await X.evaluate("apri('casa')"); await X.wait_for_timeout(300); pagine = await X.evaluate("[...document.querySelectorAll('#nav [data-k]')].map(b=>b.dataset.k)")
            async def misura(): return [await memoria(X), await X.evaluate("document.querySelectorAll('*').length")]
            async def giro():
                larghi = []
                for p in pagine:
                    await X.evaluate("p=>document.querySelector('#nav [data-k=\"'+p+'\"]').click()", p); await X.wait_for_timeout(60)
                    for i in range(await X.evaluate("document.querySelectorAll('.pgt button').length")): await X.evaluate("i=>{const b=document.querySelectorAll('.pgt button')[i];b&&b.click()}", i); await X.wait_for_timeout(40)
                    if await X.evaluate("document.documentElement.scrollWidth>innerWidth+1"): larghi.append(p)
                return larghi
            await giro(); await giro(); await X.evaluate("apri('casa')"); await X.wait_for_timeout(300); h0, n0 = await misura(); larghi = []; serie = [h0]
            for i in range(25):
                larghi += await giro()
                if i % 8 == 7: await X.evaluate(SYNC); await X.evaluate("apri('casa')"); await X.wait_for_timeout(300); serie.append(await memoria(X))
            await X.evaluate("apri('casa')"); await X.wait_for_timeout(300); h1, n1 = await misura(); serie.append(h1)
            atteso(not larghi and not err[k] and h1 - h0 < 6e6 and n1 < n0 * 1.3 + 300, f'app {k}: 25 giri di tutte le pagine ({len(pagine)}) e di tutte le schede: niente esce di lato {larghi[:3]}, nessun errore {err[k][:2]}, memoria {h0 / 1e6:.0f} → {h1 / 1e6:.0f} MB, elementi {n0} → {n1}')
            nota(f"D. app {k}: 25 giri di {len(pagine)} pagine con tutte le loro schede: memoria dopo 0, 8, 16, 24 e 25 giri {' → '.join('%.1f' % (x / 1e6) for x in serie)} MB, elementi in pagina {n0} → {n1}, nessun errore")
        # ---------- F. la consegna di domani con la rete che fa i capricci: l'invito non si legge, poi la prima sincronizzazione cade, poi va ----------
        CAOS['lat'] = (150, 600); link = await R.evaluate("FM.linkInstallazione('f')")
        N2, eN = await ctx3(b); await N2.context.route('https://api.github.com/**', lambda route: gh_caos(route, 'f2')); await N2.context.route('https://gist.githubusercontent.com/**', raw)
        await N2.goto(link); await N2.wait_for_timeout(800); await N2.click('[data-a=b]'); await N2.click('[data-a=ok]'); await N2.wait_for_timeout(300)
        DENTRO = "()=>typeof pagina!=='undefined'&&!!FM.cfg()&&FM.stato.fase==='ok'&&!document.querySelector('#cod')"
        async def tenta(copione):
            CAOS['copione']['f2'] = list(copione); await N2.fill('#cod', link); await N2.click('[data-a=inc]')
            await N2.wait_for_function("()=>(typeof pagina!=='undefined'&&!document.querySelector('#cod'))||/^Non riuscito/.test((document.querySelector('#err')||{}).textContent||'')", timeout=30000)
            return (await N2.evaluate("(document.querySelector('#err')||{}).textContent||''"))[:90]
        e1 = await tenta([True]); e2 = await tenta([False, True, True, True]); e3 = await tenta([])
        dentro = await finche(N2, DENTRO, 20000)
        atteso(e1.startswith('Non riuscito') and e2.startswith('Non riuscito') and not e3.startswith('Non riuscito') and dentro and not eN, f'consegna con la rete a singhiozzo: due tentativi falliti dicono «Non riuscito» ({e1!r}, {e2!r}) e il terzo, con lo stesso link, entra ({dentro}; errori {eN[:2]})')
        await N2.evaluate(VIA); await N2.evaluate("typeof pagina!=='undefined'&&pagina==='guida'&&apri('casa')"); await scrivi('r', 'benvenuto al secondo telefono'); await N2.evaluate(SYNC); await N2.wait_for_timeout(900); await N2.evaluate(SYNC)
        atteso(any(m[2] == 'benvenuto al secondo telefono' for m in await N2.evaluate(MSG)) and len(await N2.evaluate(MSG)) >= 300, 'il telefono appena consegnato vede subito tutta la chat di famiglia')
        N3, eN3 = await ctx3(b); await N3.context.route('https://api.github.com/**', lambda route: gh_caos(route, 'f3')); await N3.goto(link); await N3.wait_for_timeout(800); await N3.click('[data-a=b]'); await N3.click('[data-a=ok]'); await N3.wait_for_timeout(300)
        await N3.fill('#cod', link); await N3.click('[data-a=inc]'); await N3.wait_for_function("()=>/^Non riuscito/.test((document.querySelector('#err')||{}).textContent||'')||!document.querySelector('#cod')", timeout=30000); e4 = await N3.evaluate("(document.querySelector('#err')||{}).textContent||''")
        atteso(e4.startswith('Non riuscito') and await N3.evaluate("!FM.cfg()"), f'lo stesso link, usato una seconda volta da un altro telefono, non apre più niente: {e4[:110]!r}')
        nota(f"F. consegna con la rete a singhiozzo (GitHub lento, due cadute): il telefono nuovo dice «{e1[:60]}», poi «{e2[:60]}», al terzo tentativo con lo stesso link entra e vede tutta la chat; il link usato non apre più niente su un altro telefono")
        s, n = await controlla('F. dopo la consegna a un secondo telefono della stessa persona'); nota(f"F. dopo: i sette telefoni di prima restano allineati ({n} messaggi, nessuno perso con due telefoni sullo stesso ingresso)")
        await N2.context.close(); await N3.context.close()
        # ---------- E. i mezzi di tutta la città sulla mappa per mezzo minuto (app di Marco; app personale se l'interruttore è acceso) ----------
        def pac(t, c):
            l = []; n = len(c)
            while True:
                x = n % 128; n //= 128; l.append(x | 128 if n else x)
                if not n: break
            return bytes([t, *l]) + c
        def msg(tema, j): a = tema.encode(); return pac(0x30, len(a).to_bytes(2, 'big') + a + json.dumps(j).encode())
        async def mezzi_su(X, dove, nome, vai):
            aperti = []
            def su(ws):
                def m(d):
                    d = d if isinstance(d, bytes) else d.encode('latin1')
                    if d[0] == 0x10: ws.send(pac(0x20, bytes([0, 0])))
                    elif d[0] == 0x82: ws.send(pac(0x90, d[2:4] + bytes([0]))); aperti.append(ws)
                    elif d[0] == 0xC0: ws.send(bytes([0xD0, 0]))
                    elif d[0] == 0xE0 and ws in aperti: aperti.remove(ws)
                ws.on_message(m)
            await X.route_web_socket(MEZZI_FINTI, su); await X.reload(); await X.wait_for_timeout(1500); await X.evaluate(VIA); await vai()
            await X.wait_for_function("d=>{const m=document.querySelector(d+' .fm-mappa');return !!(m&&m._mappa&&m._mappa.stato().pronta&&m._mappa.stato().segni.length>=2)}", arg=dove, timeout=20000)
            for _ in range(40):
                if aperti: break
                await X.wait_for_timeout(100)
            linee = await X.evaluate("FM_MEZZI.stato().linee"); await X.evaluate("window.gc&&window.gc()")
            await X.evaluate("(()=>{window.__lt=[];try{new PerformanceObserver(l=>l.getEntries().forEach(e=>window.__lt.push(e.duration))).observe({entryTypes:['longtask']})}catch(e){};window.__f=0;const f=()=>{window.__f++;requestAnimationFrame(f)};requestAnimationFrame(f)})()")
            h0 = await memoria(X); t0 = time.time(); n = 0; e0 = len(err_di[X])
            while time.time() - t0 < 30: # 400 mezzi su 80 linee; ognuno si muove ogni 5 secondi circa, come nella prova vera (circa 80-90 messaggi al secondo)
                for _ in range(9):
                    i = RND.randrange(400); li = linee[i % len(linee)] if i < 60 and linee else 'Z%d' % (i % 70)
                    for ws in aperti: ws.send(msg('/%s/%d' % (li, 5000 + i), [45.0711 + RND.uniform(-.004, .004), 7.6857 + RND.uniform(-.006, .006), RND.randrange(360), RND.randrange(40), 1, 0, 5])); n += 1
                await X.wait_for_timeout(90)
            dur = time.time() - t0; await X.wait_for_timeout(1300); st = await X.evaluate("FM_MEZZI.stato()"); dis = await X.evaluate("d=>document.querySelector(d+' .fm-mappa')._mappa.stato().mezzi.length", dove)
            lt = await X.evaluate("window.__lt"); fps = await X.evaluate("window.__f") / (dur + 1.3); h1 = await memoria(X)
            atteso(bool(aperti) and st['mezzi'] >= 380 and 30 <= dis <= 60 and len(err_di[X]) == e0 and max(lt or [0]) < 400 and h1 - h0 < 15e6, f'{nome}: {n} posizioni in {dur:.0f} s ({n / dur:.0f} al secondo): {st["mezzi"]} mezzi ricordati, {dis} disegnati, blocchi più lunghi di 50 ms: {len(lt)} (il più lungo {max(lt or [0]):.0f} ms), memoria {h0 / 1e6:.0f} → {h1 / 1e6:.0f} MB')
            nota(f"E. {nome}: {n} posizioni in {dur:.0f} s ({n / dur:.0f} al secondo, come il server vero): {st['mezzi']} mezzi ricordati, {dis} disegnati; la pagina ridisegna {fps:.0f} volte al secondo; blocchi oltre 50 ms: {len(lt)} (max {max(lt or [0]):.0f} ms); memoria {h0 / 1e6:.1f} → {h1 / 1e6:.1f} MB")
        err_di = {app[k]: err[k] for k in chi}
        await mezzi_su(R, '#vic-fermate', 'app di Marco', lambda: R.evaluate("document.querySelector('#fmTab [data-t=muoviti]').click()"))
        A = app['a']
        if await A.evaluate("MEZZI_VIVI"): await mezzi_su(A, '[data-vic=fermate]', 'app personale', lambda: A.evaluate("document.querySelector('#nav [data-k=trasporti]').click()"))
        else: nota('E. app personale: mezzi sulla mappa spenti (interruttore MEZZI_VIVI), niente da provare')
        e = {k: v[:2] for k, v in err.items() if v}; atteso(not e, f'in tutta la prova nessun errore nelle sette app: {e}')
        await b.close()
    print('\nRAPPORTO (%d s)' % (time.time() - t_inizio)); [print(' -', x) for x in RAPPORTO]
    print('PROBLEMI:', FALLITI if FALLITI else 'nessuno')
asyncio.run(main())
if FALLITI: sys.exit(1)
