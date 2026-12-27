import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""Un solo lettore degli orari e un solo orologio (12/12/2026): FM.orari(palina) nel motore ha una memoria per palina, comune alle pagine
delle linee, a «Percorso» e a «Fermate vicine»: due richieste insieme ne fanno una sola in rete, entro 25 s il dato si riusa, dopo un errore
si aspetta 45 s e con «forza» si riprova subito. FM.orologio: un solo timer per i lavori ricorrenti, fermo ad app nascosta."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
GIU = [False]; RETE = []   # GIU: GTT e GPA non rispondono; RETE: ogni richiesta di orari arrivata in rete (palina, sito)
async def gtt_conta(route):
    u = route.request.url; m = re.search(r'(?:palina|stop)=(\w+)', u)
    if m: RETE.append((m.group(1), 'GTT' if 'gtt.to.it' in u else 'GPA'))
    if GIU[0] and m: return await route.abort()
    return await gtt3(route)
def quante(pal, sito='GTT'): return sum(1 for p, s in RETE if p == pal and s == sito)
async def main():
    global ctx
    ctx = ctx3
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        B, eB = await entra(b, R, 'b', linee=['4']); await B._c.route(re.compile(r'https://(www\.gtt|gpa\.madbob).*'), gtt_conta); await B.evaluate(VIA)
        # ---- 1. due richieste insieme per la stessa palina: una sola in rete, lo stesso risultato ----
        RETE.clear()
        r = await B.evaluate("(async()=>{const p1=FM.orari('1234'),p2=FM.orari('1234'),a=await Promise.all([p1,p2]);return {stesso:a[0]===a[1],n:a[0].t.length,primo:a[0].t[0],ts:a[0].ts,src:a[0].src,err:a[0].err,linee:[...new Set(a[0].t.map(e=>e.l))].sort()}})()")
        atteso(quante('1234') == 1 and r['stesso'], 'due richieste contemporanee per la stessa palina fanno una sola chiamata di rete: ' + str(RETE))
        adesso = await B.evaluate("(()=>{const n=new Date();return n.getHours()*60+n.getMinutes()})()")
        atteso(r['n'] == 3 and r['linee'] == ['60', '67'] and r['src'] == 'GTT' and r['err'] == '' and r['ts'] > 0, 'la risposta porta i passaggi di tutte le linee della palina, la fonte e l\'ora del dato: ' + str(r))
        atteso(set(r['primo'].keys()) >= {'m', 'rt', 'l'} and r['primo']['l'] == '67' and r['primo']['rt'] is True and 22 <= r['primo']['m'] - adesso <= 26, 'ogni passaggio ha minuti «in giornata» (anche oltre la mezzanotte), tempo reale e linea: ' + str(r['primo']) + ' adesso ' + str(adesso))
        await B.evaluate("FM.orari('1234')"); await B.evaluate("loadRT('1234','67')"); await B.evaluate("loadRT('1234','60')")
        atteso(quante('1234') == 1, 'entro 25 secondi il dato si riusa, anche per un\'altra linea della stessa palina: ' + str(RETE))
        v = await B.evaluate("[RTS['1234|67'].t.map(e=>e.l).join(), RTS['1234|60'].t.map(e=>e.l).join(), RTS['1234|67'].ts===FM.orari.nota('1234').ts]")
        atteso(v == ['67,67', '60', True], 'RTS["palina|linea"] resta, con i soli passaggi della sua linea: ' + str(v))
        await B.evaluate("FM.orari('1234',{forza:true})"); atteso(quante('1234') == 2, 'con «forza» si richiede subito anche se il dato è fresco')
        # ---- 2. (12/12/2026) «Cerca» (fermate vicine) chiede da sola gli orari, senza tasti: una riga di stato per fermata. La memoria è una sola:
        #         la pagina di una linea riusa la lettura appena fatta; un tocco sulla riga di stato riusa una lettura più nuova fatta da un'altra pagina,
        #         e chiede davvero a GTT solo se quella mostrata è già l'ultima ----
        await B.evaluate("apri('trasporti')"); await B.wait_for_timeout(900)
        iV = await B.evaluate("[...document.querySelectorAll('.pgt button')].findIndex(x=>/Cerca/i.test(x.innerText))")
        await B.locator(f'.pgt button[data-p="{iV}"]').click(); await B.wait_for_timeout(2500); await B.evaluate(APRI_FOGLIO); await B.wait_for_timeout(400)
        X = await B.evaluate("(document.querySelector('[data-vic=fermate] [data-agg]')||{dataset:{}}).dataset.agg||''")
        t = await B.evaluate(f"(document.querySelector('[data-vic=fermate] [data-cod=\"{X}\"]')||{{innerText:''}}).innerText"); q0 = quante(X)
        atteso(bool(X) and q0 <= 1 and '67' in t and 'aggiornato alle' in t and 'GTT' in t and 'Aggiorna orario' not in await B.evaluate("document.querySelector('[data-vic=fermate]').innerText"), 'in «Cerca» ci sono le fermate intorno con gli orari chiesti da soli (una lettura al massimo per fermata), e una riga di stato al posto del tasto: ' + str(X) + ' ' + str(RETE) + ' ' + t.replace('\n', ' | ')[:200])
        await B.locator('.pgt button[data-p="0"]').click(); await B.wait_for_timeout(600)
        await B.evaluate(f"document.querySelector('[data-pal=\"0-0\"]').value='{X}'; document.querySelector('[data-salva=\"0-0\"]').click()"); await B.wait_for_timeout(1200)
        atteso(quante(X) == q0 and await B.evaluate(f"!!(RTS['{X}|4']&&RTS['{X}|4'].ts)"), 'la pagina della linea riusa la lettura appena fatta in «Cerca», senza una nuova richiesta: ' + str(RETE))
        await B.evaluate(f"FM.orari('{X}',{{forza:true}})"); atteso(quante(X) == q0 + 1, 'un\'altra pagina rilegge la palina')
        await B.locator(f'.pgt button[data-p="{iV}"]').click(); await B.wait_for_timeout(900)
        await B.evaluate(f"document.querySelector('[data-vic=fermate] [data-agg=\"{X}\"]').click()"); await B.wait_for_timeout(1200)
        t = await B.evaluate(f"document.querySelector('[data-vic=fermate] [data-cod=\"{X}\"]').innerText")
        atteso(quante(X) == q0 + 1 and '67' in t and 'aggiornato' in t and 'GTT' in t, 'toccando la riga di stato in «Cerca» si riusa la lettura più nuova fatta da un\'altra pagina, senza una nuova richiesta: ' + str(RETE) + ' ' + t.replace('\n', ' | ')[:200])
        await B.evaluate(f"document.querySelector('[data-vic=fermate] [data-agg=\"{X}\"]').click()"); await B.wait_for_timeout(1200)
        atteso(quante(X) == q0 + 2, 'un secondo tocco (il dato mostrato è già l\'ultimo letto) chiede davvero a GTT: ' + str(RETE))
        # ---- 3. errore: testo, attesa di 45 secondi, «forza» riprova subito; l'ultimo dato buono resta ----
        GIU[0] = True; RETE.clear()
        e = await B.evaluate("FM.orari('777').then(r=>({err:r.err,ts:r.ts,n:r.t.length,fra:Math.round((r.next-Date.now())/1000)}))")
        atteso(e['err'] == 'GTT non risponde' and e['ts'] == 0 and e['n'] == 0 and quante('777') == 1 and quante('777', 'GPA') == 1, 'se GTT non risponde si prova GPA, poi lo si dice: ' + str(e) + str(RETE))
        atteso(40 <= e['fra'] <= 45, 'dopo un errore si aspetta 45 secondi prima di riprovare da soli: ' + str(e))
        e2 = await B.evaluate("FM.orari('777').then(r=>r.err)"); atteso(e2 == 'GTT non risponde' and len(RETE) == 2, 'nell\'attesa nessuna nuova richiesta: ' + str(RETE))
        v = await B.evaluate("FM.orari('1234',{forza:true}).then(r=>[r.err,r.t.length,r.ts>0])"); atteso(v == ['GTT non risponde', 3, True], 'dopo un errore l\'ultimo dato buono resta, con la sua ora: ' + str(v))
        v = await B.evaluate("loadRT('1234','67').then(r=>[r.err,r.t.length,r.ts>0])"); atteso(v == ['GTT non risponde', 2, True], 'e la pagina della linea vede l\'errore senza perdere i passaggi: ' + str(v))
        await B._c.set_offline(True); v = await B.evaluate("FM.orari('778').then(r=>r.err)"); await B._c.set_offline(False)
        atteso(v == 'manca la rete', 'senza rete lo si dice: ' + str(v))
        GIU[0] = False; n = len(RETE)
        e3 = await B.evaluate("FM.orari('777',{forza:true}).then(r=>({err:r.err,n:r.t.length,ts:r.ts>0,src:r.src}))")
        atteso(e3 == {'err': '', 'n': 3, 'ts': True, 'src': 'GTT'} and len(RETE) == n + 1, 'dopo un errore «forza» riprova subito, e stavolta va: ' + str(e3))
        # in «Cerca»: dopo un errore la riga di stato diventa rossa e un tocco riprova subito
        GIU[0] = True; await B.evaluate(f"document.querySelector('[data-vic=fermate] [data-agg=\"{X}\"]').click()"); await B.wait_for_timeout(1200)
        t = await B.evaluate(f"document.querySelector('[data-vic=fermate] [data-cod=\"{X}\"]').innerText"); atteso('GTT non risponde' in t and await B.evaluate(f"document.querySelector('[data-vic=fermate] [data-agg=\"{X}\"]').classList.contains('ko')"), 'Fermate vicine: se GTT non risponde lo dice sulla fermata, con la riga di stato rossa: ' + t.replace('\n', ' | ')[:160])
        GIU[0] = False; n = quante(X); await B.evaluate(f"document.querySelector('[data-vic=fermate] [data-agg=\"{X}\"]').click()"); await B.wait_for_timeout(1200)
        t = await B.evaluate(f"document.querySelector('[data-vic=fermate] [data-cod=\"{X}\"]').innerText"); atteso(quante(X) == n + 1 and '67' in t and 'aggiornato' in t, 'e al tocco dopo riprova subito, senza aspettare i 45 secondi: ' + t.replace('\n', ' | ')[:160])
        # ---- 4. un solo orologio: gira ogni 10 secondi, fermo ad app nascosta, subito al ritorno se il periodo è scaduto ----
        await B.evaluate("window._n=0; FM.orologio('prova',10000,()=>{window._n++})"); await B.wait_for_timeout(5000); n0 = await B.evaluate("_n"); await B.wait_for_timeout(15500)
        n1 = await B.evaluate("_n"); atteso(n0 == 0 and 1 <= n1 <= 2, 'il lavoro registrato parte quando è passato il suo periodo (il battito è ogni 10 secondi), non prima: ' + str([n0, n1]))
        await B.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true})"); await B.wait_for_timeout(12000)
        n2 = await B.evaluate("_n"); atteso(n2 == n1, 'ad app nascosta non gira niente: ' + str(n2))
        await B.evaluate("delete document.hidden; document.dispatchEvent(new Event('visibilitychange'))"); await B.wait_for_timeout(200)
        n3 = await B.evaluate("_n"); atteso(n3 == n2 + 1, 'al ritorno in primo piano parte subito, perché il periodo è scaduto: ' + str(n3))
        await B.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await B.wait_for_timeout(200)
        atteso(await B.evaluate("_n") == n3, 'ma non due volte di fila se il periodo non è passato')
        await B.evaluate("FM.orologio('prova')"); await B.wait_for_timeout(11000); atteso(await B.evaluate("_n") == n3, 'tolto dall\'orologio, non parte più')
        print('errori', eR + eB)
        atteso(not (eR + eB), 'nessun errore di pagina')
        await b.close()
asyncio.run(main())
if FALLITI: raise SystemExit(1)
