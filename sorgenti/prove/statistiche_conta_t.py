import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""Statistiche, la parte dei telefoni (25/12/2026): ogni app conta, settimana per settimana, le pagine e i moduli che si aprono.
1. si contano le pagine vere e i moduli, una volta per apertura: non «Oggi», non gli elenchi dei moduli, non il secondo tocco sulla pagina
   già aperta, non il modulo che l'app riapre da sola all'avvio;
2. i numeri arrivano a Regia; sui telefoni degli altri non restano;
3. numeri rovinati o scritti apposta: a Regia arrivano solo settimane e numeri nella forma attesa;
4. due telefoni con la stessa lettera: per settimana e per voce vale il numero più alto;
5. la settimana comincia il lunedì (anche a cavallo dell'anno e nel giorno del cambio dell'ora); se ne tengono quattordici, le più recenti,
   e un orologio sbagliato (avanti di un anno, indietro di settimane) non cancella le settimane vere;
6. Regia e l'app delle Carte da sola non contano niente.
Tutti i telefoni della prova hanno l'ora di Roma."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta,#pop').forEach(x=>x.hidden=true)"
LUN = "(()=>{const d=new Date();d.setHours(12,0,0,0);d.setDate(d.getDate()-((d.getDay()+6)%7));return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')})()"
SETT = "JSON.stringify((FM.mio().uso||{}).sett||{})"
async def calcio_muto(route):
    # il Calcio non esce in rete e riceve una risposta vuota ma valida: con un errore, a modulo aperto e senza dati, richiede di continuo
    if 'espncdn' in route.request.url: return await route.abort()
    await route.fulfill(status=200, content_type='application/json', body='{"events":[]}')
async def ctx_roma(b):
    c = await b.new_context(viewport={'width': 390, 'height': 800}, has_touch=True, timezone_id='Europe/Rome')
    await c.route('https://api.github.com/**', gh); await c.route(re.compile(r'https://(www\.gtt|gpa\.madbob|api\.open-meteo).*'), gtt); await c.route(SENZA_FEED, senza_feed)
    await c.route(re.compile(r'https://(site\.api\.espn\.com|a\.espncdn\.com)/.*'), calcio_muto)
    p = await c.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); p.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
    return p, errs
async def main():
    global ctx
    ctx = ctx_roma
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        D, eD = await entra(b, R, 'd'); await D.evaluate(VIA); lun = await D.evaluate(LUN)
        sett = lambda P: P.evaluate(SETT)
        async def conta(P): return json.loads(await sett(P)).get(lun, {})
        atteso(await D.evaluate("FM.idsSezione('mio').join()") == 'turni,calcio', 'il telefono di prova ha i due moduli consigliati: ' + await D.evaluate("FM.idsSezione('mio').join()"))

        # ---- 1. pagine e moduli, una volta per apertura ----
        for p in ('trasporti', 'trasporti', 'casa', 'calendario', 'mio'): await D.evaluate("p=>apri(p)", p); await D.wait_for_timeout(250)
        w = await conta(D); print('pagine:', await sett(D))
        atteso(w == {'trasporti': 1, 'calendario': 1}, 'Muoviti e Calendario contano una volta (il secondo tocco sulla pagina già aperta no); Oggi e l\'elenco dei moduli non si contano: ' + str(w))
        atteso(list(json.loads(await sett(D))) == [lun], 'i numeri stanno sotto il lunedì di questa settimana: ' + await sett(D))
        await D.evaluate("document.querySelector('[data-sezmod=turni]').click()"); await D.wait_for_timeout(700)
        atteso(await D.evaluate("FM.sezioneAperta()") == 'turni' and (await conta(D)).get('turni') == 1, 'un modulo aperto dall\'elenco conta una volta: ' + str(await conta(D)))
        await D.evaluate("document.querySelector('nav button[data-m=\"mio:calcio\"]').click()"); await D.wait_for_timeout(700)
        atteso(await D.evaluate("FM.sezioneAperta()") == 'calcio' and (await conta(D)).get('calcio') == 1, 'un modulo aperto dalla barra in basso conta una volta: ' + str(await conta(D)))
        await D.evaluate("document.querySelector('nav button[data-m=\"mio:calcio\"]').click()"); await D.wait_for_timeout(500)
        atteso((await conta(D)).get('calcio') == 1, 'toccare il tasto del modulo già aperto non lo conta di nuovo: ' + str(await conta(D)))
        await D.evaluate("apri('casa')"); await D.wait_for_timeout(250); await D.evaluate("apriAmpliamento('mio','calcio')"); await D.wait_for_timeout(600)
        atteso((await conta(D)).get('calcio') == 2, 'uscire e rientrare nel modulo conta un\'altra volta: ' + str(await conta(D)))
        await D.reload(); await D.wait_for_timeout(1800); await D.evaluate(VIA)
        atteso(await D.evaluate("FM.sezioneAperta()") == 'calcio', 'riaprendo l\'app entro mezz\'ora si ritrova il modulo dov\'era')
        atteso((await conta(D)).get('calcio') == 2, 'il modulo che l\'app riapre da sola all\'avvio non conta come apertura: ' + str(await conta(D)))
        g0 = await D.evaluate("Object.values(FM.mio().uso.g).reduce((a,b)=>a+b,0)"); await D.evaluate("FM.uso()")
        atteso(await D.evaluate("Object.values(FM.mio().uso.g).reduce((a,b)=>a+b,0)") == g0 + 1, 'le aperture dell\'app per giorno si contano come prima')
        atteso('trasporti' not in await D.evaluate("JSON.stringify(FM.mio().uso.s||{})"), 'i vecchi totali «da sempre» non crescono più: ' + await D.evaluate("JSON.stringify(FM.mio().uso.s||{})"))

        # ---- 2. arrivano a Regia; sui telefoni degli altri non restano ----
        B, eB = await entra(b, R, 'b'); await B.evaluate(VIA)
        for X in (D, R, B): await X.evaluate("FM.sync()"); await X.wait_for_timeout(1100)
        r = await R.evaluate("JSON.stringify(((FM.tutti().d||{}).uso||{}).sett||null)"); print('a Regia:', r)
        atteso(json.loads(r or 'null') == {lun: {'trasporti': 1, 'calendario': 1, 'turni': 1, 'calcio': 2}}, 'Regia riceve i numeri della settimana: ' + str(r))
        atteso(await B.evaluate("!!FM.tutti().d && FM.tutti().d.uso === undefined"), 'sul telefono di un altro i numeri d\'uso non restano: ' + await B.evaluate("JSON.stringify((FM.tutti().d||{}).uso)||'niente'"))
        atteso(await R.evaluate("!!((FM.tutti().d||{}).uso||{}).g"), 'a Regia restano anche le aperture per giorno')
        # la pagina di Regia con i numeri veri di un telefono vero: nomi giusti, chi li usa, e nessuno «da aggiornare» (stessa versione degli ingressi)
        await R.evaluate(VIA); await R.click('#fmMenuBtn'); await R.wait_for_timeout(250); await R.click('#fmMenuV [data-k=stat]'); await R.wait_for_timeout(1500)
        await R.click('#fmCorpo [data-st-per="0"]'); await R.wait_for_timeout(300)
        voci = await R.evaluate("[...document.querySelectorAll('#fmCorpo .st-uso .st-b')].map(b=>[b.querySelector('.st-v').textContent.trim(), [...b.querySelectorAll('.ch .chi')].map(s=>s.textContent).join(''), +b.querySelector('.ch b').textContent])")
        atteso(voci == [['⚽ Calcio', 'D', 2], ['🗓️ Calendario', 'D', 1], ['🚋 Muoviti', 'D', 1], ['🗓️ Calendario e turni', 'D', 1]], 'in Statistiche di Regia i numeri del telefono vero, col nome di pagine e moduli: ' + str(voci))
        st = await R.evaluate("[...document.querySelectorAll('#fmCorpo .st-p')].map(p=>p.dataset.st+': '+p.querySelector('.st-stato').innerText.replace(/\\s+/g,' ').trim())")
        atteso(any(re.fullmatch(r'd: \d+ in 7 giorni', x) for x in st) and 'da aggiornare' not in ' '.join(st), 'un telefono appena collegato ha la versione pubblicata: non risulta «da aggiornare»: ' + str(st))
        atteso(await R.evaluate("FM.tutti().d.ver") == await R.evaluate("fetch('/family/a/version.json',{cache:'no-store'}).then(r=>r.json()).then(j=>j.v)"), 'la versione scritta dal telefono è quella pubblicata degli ingressi')

        # ---- 3. numeri rovinati o scritti apposta ----
        await D.evaluate("""lun=>{const m=FM.mio(); m.uso.sett={[lun]:{calcio:2,'<img src=x onerror="window._xss=1">':5,'<b>x</b>':3,turni:'<b>7</b>',carte:-4,lista:1e12,semestre:2.6},
          'non una data':{calcio:9},'2026-12-14':'testo','2026-12-07':{calendario:4},'2026-13-99':[1,2]}; return FM.sync()}""", lun); await D.wait_for_timeout(1300)
        n0 = len(eR); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1300)
        r = json.loads(await R.evaluate("JSON.stringify(((FM.tutti().d||{}).uso||{}).sett||null)") or 'null'); print('rovinati, a Regia:', r)
        atteso(r == {lun: {'calcio': 2, 'turni': 0, 'carte': 0, 'lista': 99999, 'semestre': 3}, '2026-12-14': {}, '2026-12-07': {'calendario': 4}}, 'a Regia arrivano solo settimane (date) e voci semplici con numeri interi da 0 a 99999: ' + str(r))
        atteso(len(eR) == n0 and not await R.evaluate("!!window._xss"), 'nessun errore in Regia con i numeri rovinati')

        # ---- 4. due telefoni con la stessa lettera: vale il numero più alto ----
        await D.evaluate("lun=>{FM.mio().uso.sett={[lun]:{calcio:2,turni:1}}; return FM.sync()}", lun); await D.wait_for_timeout(1300)
        D2, eD2 = await entra(b, R, 'd'); await D2.evaluate(VIA); await D2.evaluate("FM.sync()"); await D2.wait_for_timeout(1300)
        atteso(await conta(D2) == {'calcio': 2, 'turni': 1}, 'il secondo telefono della stessa persona parte dai numeri del primo: ' + await sett(D2))
        await D.evaluate("lun=>{FM.mio().uso.sett[lun].calcio=5}", lun)
        for _ in range(3): await D2.evaluate("FM.uso('turni')")
        for X in (D, D2, D, D2): await X.evaluate("FM.sync()"); await X.wait_for_timeout(1100)
        atteso(await conta(D2) == {'calcio': 5, 'turni': 4}, 'uniti i due telefoni, per ogni voce resta il numero più alto: ' + await sett(D2))
        atteso((await conta(D)).get('calcio') == 5, 'il primo telefono non perde i suoi: ' + await sett(D))

        # ---- 5. la settimana comincia il lunedì; se ne tengono quattordici, e l'orologio sbagliato non cancella niente ----
        for quando, attesa in (('2027-01-03T23:30:00+01:00', '2026-12-28'), ('2027-01-04T00:10:00+01:00', '2027-01-04'), ('2027-03-28T23:50:00+02:00', '2027-03-22'), ('2027-03-29T00:20:00+02:00', '2027-03-29')):
            await D.clock.set_fixed_time(quando); await D.evaluate("FM.uso('calendario')"); s = json.loads(await sett(D))
            atteso(s.get(attesa, {}).get('calendario') == 1, f'alle {quando[11:16]} del {quando[:10]} si conta nella settimana di lunedì {attesa}: ' + str(sorted(s)))
        s = sorted(json.loads(await sett(D))); print('settimane tenute:', s); vere = sorted({lun, '2026-12-28', '2027-01-04', '2027-03-22', '2027-03-29'})
        atteso(s == vere, 'passati tre mesi le settimane di prima non si cancellano contando (quelle in più le toglie il limite di quattordici): ' + str(s))
        # la data del telefono cambiata per un gioco: un anno avanti, poi indietro di mesi. Le settimane vere restano tutte
        await D.clock.set_fixed_time('2028-06-15T12:00:00+02:00'); await D.evaluate("FM.uso('calendario')"); s1 = sorted(json.loads(await sett(D)))
        atteso(s1 == sorted(vere + ['2028-06-12']), 'orologio avanti di un anno: si conta nella settimana sbagliata ma quelle vere restano: ' + str(s1))
        await D.clock.set_fixed_time('2026-11-30T12:00:00+01:00'); await D.evaluate("FM.uso('calendario')"); s2 = sorted(json.loads(await sett(D)))
        atteso(s2 == sorted(vere + ['2028-06-12', '2026-11-30']), 'orologio indietro di mesi: le settimane più recenti non si cancellano: ' + str(s2))
        await D.clock.set_fixed_time('2027-03-29T00:20:00+02:00')
        await D.evaluate("()=>{const w=FM.mio().uso.sett; for(let i=0;i<45;i++){const d=new Date(2026,7,3+7*i,12); w[d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')]={calendario:1}} FM.uso('guida')}")
        s = sorted(json.loads(await sett(D)))
        atteso(len(s) == 14 and s[-1] == '2028-06-12' and s[0] == '2027-03-15' and '2027-03-29' in s, 'con cinquanta settimane in memoria ne restano quattordici, le più recenti (quella in corso c\'è): ' + str(s))

        # ---- 6. Regia e le Carte da sole non contano ----
        await R.evaluate("FM.apriModulo('calcio'); FM.uso('trasporti')")
        atteso(await R.evaluate(SETT) == '{}', 'Regia non conta le pagine e i moduli che apre Marco: ' + await R.evaluate(SETT))
        K, eK = await ctx(b); await K.goto('http://localhost:8766/carte/'); await K.wait_for_timeout(1500)
        atteso(await K.evaluate("!!(window.FM && FM.moduli && FM.moduli.carte)") and await K.evaluate(SETT) == '{}', 'l\'app delle Carte da sola non conta niente: ' + await K.evaluate(SETT))
        print('errori', eR + eD + eB + eD2 + eK); atteso(not (eR + eD + eB + eD2 + eK), 'nessun errore nelle pagine')
        await b.close()
asyncio.run(main())
