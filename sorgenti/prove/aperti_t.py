import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # la prova usa la chat: Regia dà il modulo «Messaggi»
"""Difetti aperti corretti (12/12/2026): «Lo vedono» nel calendario (Tutti acceso, i nomi invitano); messaggi senza rete in attesa
(🕓) che partono da soli; indirizzi toccabili nei messaggi; Carte: la patta nello storico e «annulla» esatto al limite −99; Turni:
inizio = fine non vale 24 ore, permesso e malattia nel riepilogo, ore vere nella notte del cambio dell'ora; il velo di benvenuto una
volta al giorno; alla ricarica si torna alla pagina (e all'ampliamento) di prima, ma non dopo 30 minuti; niente nomi doppi nelle Liste
e negli impegni dei Turni; la guida dice quello che l'app fa; la metro legge dal lettore unico degli orari."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
GIU = re.compile(r'https://(api\.github\.com|www\.gtt|gpa\.madbob|api\.open-meteo).*')
async def _giu(route): await route.abort()
async def rete(p, c_e):
    """Toglie (c_e=False) o ridà (True) la rete a un telefono, GitHub finto compreso."""
    await p._c.set_offline(not c_e)
    if c_e: await p._c.unroute(GIU, _giu)
    else: await p._c.route(GIU, _giu)
async def main():
    global ctx
    ctx = ctx3
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx3(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        A, eA = await entra(b, R, 'a')
        # ---- 6. il velo di benvenuto: una volta al giorno, non a ogni apertura ----
        await A.reload(); await A.wait_for_timeout(1500)
        atteso(await A.evaluate("!!document.querySelector('.benv')") == (datetime.date.today() <= datetime.date(2026, 12, 26)), 'alla prima apertura del giorno il velo di benvenuto c\'è (fino al 26 dicembre)')
        await A.evaluate(VIA); await A.reload(); await A.wait_for_timeout(1500)
        atteso(not await A.evaluate("!!document.querySelector('.benv')"), 'riaprendo l\'app nello stesso giorno il velo non torna')
        await A.evaluate("L.set('benv-giorno','ieri')"); await A.reload(); await A.wait_for_timeout(1500)
        atteso(await A.evaluate("!!document.querySelector('.benv')") == (datetime.date.today() <= datetime.date(2026, 12, 26)), 'il giorno dopo torna (fino al 26 dicembre)')
        await A.evaluate(VIA)
        # ---- 1. Calendario, «Lo vedono»: Tutti acceso e nomi spenti; toccare un nome invita solo quello ----
        await A.evaluate("apri('calendario')"); await A.wait_for_timeout(600)
        st = await A.evaluate("[...document.querySelectorAll('.persone button')].map(x=>x.getAttribute('aria-pressed'))")
        atteso(st[0] == 'true' and all(x == 'false' for x in st[1:]), 'Lo vedono: in partenza è acceso solo «Tutti» ' + str(st))
        atteso('tutta la famiglia' in await A.inner_text('.pers-dice'), 'e sotto c\'è scritto che lo vede tutta la famiglia')
        await A.evaluate("document.querySelector('#fmEn').value='Per tutti'; document.querySelector('[data-a=nuovo]').click()"); await A.wait_for_timeout(500)
        atteso(await A.evaluate("FM.eventi().find(x=>x.n==='Per tutti').per") == 'tutti', 'chi non tocca niente: lo vedono tutti')
        await A.evaluate("document.querySelector('.persone [data-pers=b]').click()"); await A.wait_for_timeout(300); await A.evaluate("FM.sync()"); await A.wait_for_timeout(1200)  # la scelta resta anche dopo una sincronizzazione
        st = await A.evaluate("[...document.querySelectorAll('.persone button[aria-pressed=true]')].map(x=>x.dataset.pers||'tutti')")
        atteso(st == ['b'], 'toccato un nome: «Tutti» si spegne e resta scelto solo quel nome ' + str(st))
        atteso('tu e ' in (await A.inner_text('.pers-dice')).lower(), 'la riga sotto dice chi lo vede: ' + await A.inner_text('.pers-dice'))
        await A.evaluate("document.querySelector('#fmEn').value='Solo Bice'; document.querySelector('[data-a=nuovo]').click()"); await A.wait_for_timeout(500)
        atteso(await A.evaluate("FM.eventi().find(x=>x.n==='Solo Bice').per") == ['b'], 'l\'evento è per la persona toccata')
        await A.evaluate("document.querySelector('.persone [data-pers=b]').click(); document.querySelector('.persone [data-pers=b]').click(); document.querySelector('.persone [data-tutti]').click()"); await A.wait_for_timeout(150)
        st = await A.evaluate("[...document.querySelectorAll('.persone button[aria-pressed=true]')].map(x=>x.dataset.pers||'tutti')"); atteso(st == ['tutti'], '«Tutti» riaccende tutti e spegne i nomi ' + str(st))
        await A.set_viewport_size({'width': 320, 'height': 568}); await A.wait_for_timeout(300); atteso(not await A.evaluate(CHK), 'calendario a 320 punti: ' + str(await A.evaluate(CHK))); await A.set_viewport_size({'width': 390, 'height': 844})
        # ---- 3. indirizzi toccabili nei messaggi ----
        await A.evaluate("apri('messaggi')"); await A.wait_for_timeout(600)
        await A.evaluate("FM.invia('guarda https://www.gtt.to.it/cms/percorari?x=1&y=2, poi <b>dimmi</b> javascript:alert(1) e ftp://no.it')"); await A.wait_for_timeout(500)
        ln = await A.evaluate("[...document.querySelectorAll('.thread .msg a')].map(a=>[a.getAttribute('href'),a.target,a.rel,a.textContent])")
        atteso(len(ln) == 1 and ln[0][0] == 'https://www.gtt.to.it/cms/percorari?x=1&y=2' and ln[0][1] == '_blank' and 'noopener' in ln[0][2], 'l\'indirizzo https si tocca (nuova scheda, noopener), senza la virgola finale: ' + str(ln))
        atteso(await A.evaluate("!document.querySelector('.thread .msg b:not(:first-child), .thread .msg script') && document.querySelector('.thread .msg.me').textContent.includes('<b>dimmi</b>')"), 'il resto resta testo: niente HTML interpretato, niente javascript: o ftp:')
        # ---- 2. messaggi senza rete: in attesa, poi partono da soli ----
        for X in (A, R): await X.evaluate("FM.sync()"); await X.wait_for_timeout(900)
        atteso('🕓' not in await A.inner_text('.thread'), 'con la rete il messaggio scritto nello spazio ha la spunta, non l\'orologio')
        await rete(A, False); await A.evaluate("FM.invia('scritto in galleria')"); await A.wait_for_timeout(2500)
        ult = await A.evaluate("[...document.querySelectorAll('.thread .msg.me')].pop().innerText")
        atteso('🕓' in ult and 'attesa' in ult and '✓' not in ult, 'senza rete il messaggio è «in attesa», senza spunta: ' + ult.replace('\n', ' | '))
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(900)
        atteso(await R.evaluate("FM.messaggi().filter(m=>m.x==='scritto in galleria').length") == 0, 'e infatti agli altri non è arrivato')
        await rete(A, True); await A.evaluate("window.dispatchEvent(new Event('online'))"); await A.wait_for_timeout(2500)
        ult = await A.evaluate("[...document.querySelectorAll('.thread .msg.me')].pop().innerText")
        atteso('🕓' not in ult and '✓' in ult, 'tornata la rete parte da solo e prende la spunta: ' + ult.replace('\n', ' | '))
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(900)
        atteso(await R.evaluate("FM.messaggi().filter(m=>m.x==='scritto in galleria').length") == 1, 'ed è arrivato una volta sola')
        # ---- 8. Liste: niente nomi doppi ----
        await A.evaluate("apriAmpliamento('noi','lista')"); await A.wait_for_timeout(900)
        for _ in range(2):
            await A.evaluate("document.querySelector('[data-a=nuova]').click()"); await A.wait_for_timeout(200)
            await A.fill('#lsN', 'Regali'); await A.evaluate("document.querySelector('[data-a=crea]').click()"); await A.wait_for_timeout(300)
        nomi = await A.evaluate("[...document.querySelectorAll('.ls-ch [data-lista]')].map(x=>x.textContent.trim())")
        atteso(any(x.endswith('Regali') for x in nomi) and any('Regali 2' in x for x in nomi) and 'Regali 2' in await A.inner_text('.ls-dice'), 'due liste con lo stesso nome: la seconda si chiama «Regali 2», e lo dice: ' + str(nomi))
        for x in ('latte', 'Latte '):
            await A.fill('#lsX', x); await A.evaluate("document.querySelector('[data-a=add]').click()"); await A.wait_for_timeout(250)
        atteso(await A.evaluate("document.querySelectorAll('[data-v]').length") == 1 and 'già' in await A.inner_text('.ls-dice'), 'la stessa voce non si aggiunge due volte, con un avviso gentile')
        # ---- 7. ricarica: si torna alla pagina e all'ampliamento di prima; dopo 30 minuti vale «apri su…» ----
        await A.reload(); await A.wait_for_timeout(1800); await A.evaluate(VIA)
        atteso(await A.evaluate("pagina") == 'noi' and await A.evaluate("FM.sezioneAperta()") == 'lista' and await A.locator('#lsX, #lsN').count() >= 1, 'ricaricata: si riapre la Lista che era aperta')
        await A.evaluate("apri('trasporti')"); await A.wait_for_timeout(500); await A.reload(); await A.wait_for_timeout(1500); await A.evaluate(VIA)
        atteso(await A.evaluate("pagina") == 'trasporti', 'ricaricata: si riapre Muoviti')
        await A.evaluate("(()=>{const u=L.get('ultima',null); u.t=Date.now()-31*60000; removeEventListener('pagehide',ricorda); localStorage.setItem(PRE+'ultima',JSON.stringify(u)); window.ricorda=()=>{}})()")
        await A.evaluate("(()=>{const s=Storage.prototype.setItem; Storage.prototype.setItem=function(k,v){ if(String(k).endsWith('ultima')) return; return s.call(this,k,v) }})()")
        await A.reload(); await A.wait_for_timeout(1500); await A.evaluate(VIA)
        atteso(await A.evaluate("pagina") == await A.evaluate("pref().inizio||'casa'") and await A.evaluate("pagina") == 'casa', 'dopo più di 30 minuti l\'avvio è a freddo: vale la scelta «Quando apro Family voglio vedere»')
        # ---- 9. la guida dice quello che l'app fa ----
        await A.evaluate("apri('guida')"); await A.wait_for_timeout(500); g = await A.inner_text('#main')
        atteso('Aggiorna orario' not in g and '🔄' not in g and 'I miei mezzi' in g and 'Cerca' in g and 'Metro' in g and 'Altro' in g and 'trascina' in g.lower() and 'sono a casa' not in g and 'Sono arrivato' not in g and 'Check-in' not in g, 'la guida parla delle schede di Muoviti, di «I miei mezzi» e del trascinare, non di tasti che non ci sono più')
        atteso(not await A.evaluate(CHK), 'guida: impaginazione ' + str(await A.evaluate(CHK)))
        # ---- 10. la metro legge dal lettore unico: una richiesta sola per stazione, la stessa memoria di FM.orari ----
        n0 = len(CH); t1 = await A.evaluate("Promise.all([FM.metroPassaggi('8224','BENGASI',true), FM.orari('8224')]).then(([t,o])=>[t.length, o.src, FM.orari.nota('8224').ts>0])")
        atteso(CH[n0:].count('8224') == 1 and t1[2], 'metro e lettore unico insieme: una richiesta sola a GTT per la stazione ' + str(CH[n0:]) + ' ' + str(t1))
        # ---- 4. Carte: la patta nello storico; annulla esatto al limite −99 ----
        C, eC = await entra(b, R, 'c'); await C.evaluate(VIA); await C.evaluate("apriAmpliamento('mio','carte')"); await C.wait_for_timeout(1300); await C.evaluate(VIA)
        X = "FM.moduli.carte.prova"
        await C.evaluate("document.querySelector('[data-modo=\"commander\"]')&&document.querySelector('[data-modo=\"commander\"]').click()"); await C.wait_for_timeout(200)
        await C.evaluate("document.querySelector('[data-a=\"inizia\"]').click()"); await C.wait_for_timeout(500); await C.evaluate("(document.querySelector('.cg-f [data-cg=chiudifoglio]')||{click(){}}).click()"); await C.wait_for_timeout(200)
        atteso(await C.evaluate(X + ".partita().cmd") > 0, 'partita Commander aperta')
        r = await C.evaluate("(()=>{const X=" + X + ", P=X.partita(), g=P.g[0]; g.v=-95; X.tocco(0,'cd',10,1); const dopo=g.v; X.annulla(); return [dopo, g.v, g.cd[1]]})()")
        atteso(r == [-99, -95, 0], 'danno da comandante al limite −99: «annulla» rimette la vita di prima (−95) ' + str(r))
        r = await C.evaluate("(()=>{const X=" + X + ", P=X.partita(), g=P.g[0]; g.v=40; X.tocco(0,'v',-200); const giu=g.v; X.annulla(); const a=g.v; X.tocco(0,'cd',3,1); X.annulla(); return [giu, a, g.v, g.cd[1], g.ko]})()")
        atteso(r == [-99, 40, 40, 0, ''], 'anche gli altri tocchi tornano esatti: ' + str(r))
        await C.evaluate(X + ".partita().g.forEach(g=>{g.v=1})"); n = await C.evaluate(X + ".partita().g.length")
        await C.evaluate("(()=>{const X=" + X + ", P=X.partita(); P.g.forEach((g,i)=>{ if(i<P.g.length-1){ g.v=0; g.ko='vita' } }); })()")
        await C.evaluate("document.querySelector('.cg-meno[data-i=\"%d\"]').click()" % (n - 1)); await C.wait_for_timeout(300)
        atteso('patta' in (await C.inner_text('.cg-f')).lower() and await C.locator('.cg-f [data-cg=segnapatta]').count() == 1, 'cadono tutti: partita patta, con il tasto per segnarla')
        await C.evaluate("document.querySelector('.cg-f [data-cg=segnapatta]').click()"); await C.wait_for_timeout(600)
        s0 = await C.evaluate(X + ".storico()[0]"); pag = await C.inner_text('#main')
        atteso(bool(s0) and s0.get('pt') == 1 and s0['v'] == '' and len(s0['g']) == n, 'la patta è nello storico: ' + str({k: s0[k] for k in ('v', 'g', 'pt')} if s0 else None))
        atteso('patta' in pag.lower() and await C.locator('.cr-patte').count() == 1, 'e si vede nella serata e nelle ultime partite')
        atteso(await C.evaluate(X + ".serata().every(x=>x[1]===0)"), 'la patta non dà vittorie a nessuno')
        # ---- 5. Turni ----
        D, eD = await entra(b, R, 'd'); await D.evaluate(VIA); await D.evaluate("apriAmpliamento('mio','turni')"); await D.wait_for_timeout(1300); await D.evaluate(VIA)
        T = "FM.moduli.turni.prova"
        await D.evaluate("""FM.salvaModulo('turni',{turni:{'2026-12-14':{tipo:'lavoro',da:'07:00',a:'07:00',p:0},'2026-12-15':{tipo:'lavoro',da:'08:00',a:'14:00',p:0},'2026-12-16':{tipo:'permesso'},'2026-12-17':{tipo:'malattia'},'2026-12-18':{tipo:'malattia'},
            '2027-03-27':{tipo:'lavoro',da:'22:00',a:'06:00',p:0},'2026-10-24':{tipo:'lavoro',da:'22:00',a:'06:00',p:0},'2026-10-17':{tipo:'lavoro',da:'22:00',a:'06:00',p:0}},eventi:[],imp:{da:'08:00',a:'14:00',p:0},primo:Date.now()})""")
        await D.evaluate("apri('casa')"); await D.evaluate("apriAmpliamento('mio','turni')"); await D.wait_for_timeout(900)
        r = await D.evaluate("(()=>{const X=" + T + ", d=X.dati(), dic=X.calcola(d,2026,11), mar=X.calcola(d,2027,2), ott=X.calcola(d,2026,9);"
                             "return {uguale:(dic.G['2026-12-14']||{lav:0}).lav, normale:dic.G['2026-12-15'].lav, marzo:mar.G['2027-03-27'].lav, ottobre:ott.G['2026-10-24'].lav, solita:ott.G['2026-10-17'].lav,"
                             "leg:[X.legale('2027-03-28'),X.legale('2026-10-25'),X.legale('2026-10-18'),X.legale('2027-03-21')], vera:[X.durataVera(d.turni['2027-03-27'],'2027-03-27'),X.durataVera(d.turni['2026-10-24'],'2026-10-24')], avv:(X.avvisiDi(d,2026,11,dic.sett).A['2026-12-14']||[]).join(' ')}})()")
        print('turni:', r)
        atteso(r['uguale'] == 0 and r['normale'] == 360 and 'uguali' in r['avv'], 'un turno 07:00–07:00 non conta 24 ore e ha il suo avviso: ' + r['avv'])
        atteso(r['marzo'] == 420 and r['ottobre'] == 540 and r['solita'] == 480 and r['leg'] == [-1, 1, 0, 0] and r['vera'] == [420, 540], 'notte del cambio dell\'ora: 7 ore a marzo, 9 a ottobre, 8 le altre notti')
        await D.evaluate("document.querySelector('[data-g=\"2026-12-14\"]').click()"); await D.wait_for_timeout(500)
        atteso('uguali' in await D.inner_text('.tu-giorno') and '24 h' not in await D.inner_text('.tu-giorno'), 'nel giorno c\'è l\'avviso «inizio e fine uguali» e niente 24 h')
        await D.click('.tu-tabs [data-pag="1"]'); await D.wait_for_timeout(500); mese = await D.evaluate("document.querySelectorAll('.tu-pag .calpg')[1].innerText.replace(/\\n/g,' | ')")
        atteso('Permesso: 1 giorno' in mese and 'Malattia: 2 giorni' in mese and 'circa 12 h' in mese and '⏱ Ore | 6 h' in mese, 'nel riepilogo del mese permesso e malattia (giorni e ore), non sommati alle 6 ore lavorate: ' + mese[:260])
        await D.set_viewport_size({'width': 320, 'height': 568}); await D.wait_for_timeout(400); atteso(not await D.evaluate(CHK), 'riepilogo dei turni a 320 punti: ' + str(await D.evaluate(CHK))); await D.set_viewport_size({'width': 390, 'height': 844})
        await D.click('.tu-tabs [data-pag="0"]'); await D.wait_for_timeout(400)
        for _ in range(2):
            await D.evaluate("document.querySelector('.tu-imp2').open=true"); await D.fill('#evX', 'Dentista'); await D.evaluate("document.querySelector('[data-a=evento]').click()"); await D.wait_for_timeout(400)
        atteso(await D.evaluate("FM.datiModulo('turni').eventi.filter(e=>e.x==='Dentista').length") == 1 and 'già' in await D.inner_text('.tu-imp2'), 'lo stesso impegno nello stesso giorno non si ripete, con un avviso gentile')
        await D.evaluate("(()=>{const k='2027-03-27'; const d=new Date(k+'T12:00'); document.querySelector('[data-a=dopo]').click(); document.querySelector('[data-a=dopo]').click(); document.querySelector('[data-a=dopo]').click()})()"); await D.wait_for_timeout(300)
        await D.evaluate("document.querySelector('[data-g=\"2027-03-27\"]').click()"); await D.wait_for_timeout(500); gi = await D.inner_text('.tu-giorno')
        atteso('7 h' in gi and 'ora legale' in gi, 'la notte del 27 marzo 2027: 7 ore vere, con la spiegazione: ' + gi.replace('\n', ' | ')[-160:])
        print('errori', eR + eA + eC + eD)
        atteso(not (eR + eA + eC + eD), 'nessun errore di pagina')
        await b.close()
asyncio.run(main())
if FALLITI: raise SystemExit(1)
