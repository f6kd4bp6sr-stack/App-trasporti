import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # la prova usa la chat: Regia dà il modulo «Messaggi»
# Prova del «Libro delle barzellette» (sezione ⭐ angolo di b): dati (le classiche più le raccolte di casa, dal 17/12/2026), barzelletta del giorno,
# risposta coperta, pagine, indice dei capitoli, scioglilingua, preferite e segnalibro dopo la riapertura, «Raccontala alla famiglia»,
# impaginazione a 320/375/393 punti (indice e ogni capitolo).
import asyncio, json
M="FM.moduli.barzellette"
async def apri_libro(E):
    await E.evaluate("document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())")
    sez=await E.evaluate("sezioniAttive()")
    await E.evaluate("apri('%s')" % ('angolo' if 'angolo' in sez else sez[0])); await E.wait_for_timeout(900)
    if await E.locator('[data-sezmod=barzellette]').count(): await E.click('[data-sezmod=barzellette]'); await E.wait_for_timeout(900)
    atteso(await E.evaluate(M+".pronto()")==1, 'le raccolte di casa (barzellette-testi.json) sono arrivate')
    await E.wait_for_timeout(300)
    return sez
async def capitolo(E, c):
    """Sceglie un capitolo dall'indice (lo apre se non è già aperto)."""
    for giro in range(3):
        if await E.locator('.bz-indice').count(): break
        if giro: print('tocco perso su «indice» (il foglio si ridisegnava in quell\'istante): si ritocca, capitolo', c, 'giro', giro)
        await E.click('[data-bz=indice]'); await E.wait_for_timeout(200)
    await E.click(f'.bz-indice [data-cat={c}]'); await E.wait_for_timeout(300)
async def num(E): return (await E.locator('.bz-num').inner_text()).strip()
async def testo(E): return await E.evaluate("document.querySelector('.bz-d').textContent")
async def striscia(E, da, a):
    """Scorrimento col dito sul foglio (eventi di tocco finti, come nella prova dei turni)."""
    await E.evaluate("""([da,a])=>{const el=document.querySelector('.bz-d');const t=(type,x)=>{const ev=new Event(type,{bubbles:true});ev.touches=[{clientX:x,clientY:300}];ev.changedTouches=[{clientX:x,clientY:300}];el.dispatchEvent(ev)};t('touchstart',da);t('touchmove',(da+a)/2);t('touchend',a)}""",[da,a])
    await E.wait_for_timeout(450)
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'b')
        await E.set_viewport_size({'width':393,'height':852})
        sez=await apri_libro(E)
        print('sezioni',sez,'| pagina:', await E.evaluate("[...document.querySelector('#main').innerText].slice(0,110).join('').replace(/\\n/g,' | ')"))
        atteso(await E.locator('.bz-foglio').count()==1, 'il libro delle barzellette si apre nella sezione di b')

        # ---- i dati: quante, per categoria, doppioni, lunghezza ----
        el1=await E.evaluate(M+".elenco"); n1=len(el1); ncl=await E.evaluate(M+".classiche")
        vol=await E.evaluate(M+".volumi()"); print('volumi',vol)
        MOD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','family','moduli')
        fv=[json.load(open(os.path.join(MOD,'barzellette-testi.json' if n==1 else f'barzellette-testi-{n}.json'),encoding='utf-8')) for n in range(1,vol['volumi']+1)]
        nv=[sum(len(v) for v in f['capitoli'].values()) for f in fv]
        atteso(vol['scaricati']==1 and n1-ncl==nv[0]==250 and vol['totale']==ncl+sum(nv)==ncl+fv[0]['totale'], f'all\'apertura solo il primo volume delle raccolte (250 testi su {sum(nv)}, in {len(nv)} volumi): {vol}')
        atteso(len(nv)>=4 and all(x==250 for x in nv[:-1]) and 0<nv[-1]<=250 and not os.path.exists(os.path.join(MOD,f'barzellette-testi-{len(nv)+1}.json')), f'i volumi pubblicati: {nv}')
        atteso(all(len(f['capitoli'])>=12 for f in fv[:-1]), 'ogni volume ha un po\' di tutti i capitoli: %s' % [len(f['capitoli']) for f in fv])
        # ---- si scarica mentre si legge: in un capitolo con poche pagine arrivano subito altri volumi, senza cambiare pagina ----
        await capitolo(E,'animali'); await E.wait_for_timeout(1500)
        t0=await testo(E); v2=await E.evaluate(M+".volumi()"); nt=len(await E.evaluate(M+".ordine('animali')"))
        atteso(v2['scaricati']>1 and nt>=16 and await num(E)==f'1 di {nt}', f'aprendo «Animali» (poche pagine nel primo volume) arrivano altri volumi: {v2}, {nt} pagine, {await num(E)}')
        for _ in range(nt-3): await E.click('[data-bz=av]')
        await E.wait_for_timeout(1500); v3=await E.evaluate(M+".volumi()"); nt3=len(await E.evaluate(M+".ordine('animali')"))
        atteso(v3['scaricati']>v2['scaricati'] and nt3>nt and await num(E)==f'{nt-2} di {nt3}', f'arrivati in fondo ne arrivano altri, e si resta sulla stessa pagina: {v3}, {await num(E)}')
        # preferita di un volume non ancora scaricato: non si perde, e le Preferite scaricano quello che manca
        ultimo=fv[-1]['capitoli']; cu=next(iter(ultimo)); x=ultimo[cu][0]; lontana={'c':cu,'d':x[0],'x':1}
        if x[1]: lontana['r']=x[1]
        kl=await E.evaluate(M+".chiave(%s)" % json.dumps(lontana)); atteso(await E.evaluate("k=>!(k in Object.fromEntries("+M+".elenco.map(b=>["+M+".chiave(b),1])))", kl), 'la preferita dell\'ultimo volume non è ancora scaricata')
        await E.evaluate("k=>FM.salvaModulo('barzellette',{pref:[k]})", kl); await E.wait_for_timeout(400)
        await capitolo(E,'pref'); await E.wait_for_timeout(2500)
        atteso(await E.evaluate(M+".volumi().scaricati")==len(nv) and await num(E)=='1 di 1' and await testo(E)==x[0], 'le Preferite scaricano i volumi che mancano e la mostrano: '+await num(E))
        await E.evaluate("FM.salvaModulo('barzellette',{pref:[]})"); await E.wait_for_timeout(400)
        atteso(await E.evaluate(M+".caricaTutte()") is True, 'tutti i volumi scaricati')
        el=await E.evaluate(M+".elenco"); await capitolo(E,'tutte')
        cat={}
        for x in el: cat[x['c']]=cat.get(x['c'],0)+1
        print('barzellette',len(el),'| per categoria',cat)
        capi=await E.evaluate(M+".capitoli"); CAPI=[c['id'] for c in capi]
        cla=el[:ncl]
        atteso(200<=ncl<=300 and not any(x.get('x') for x in cla) and all(x.get('x') for x in el[ncl:]), f'prima le classiche (tra 200 e 300: {ncl}), poi le raccolte di casa')
        atteso(len(el)-ncl==sum(nv) and 900<=sum(nv)<=1500, f'dalle raccolte di casa una scelta di un migliaio (alleggerita il 18/12/2026), senza doppioni ({len(el)-ncl})')
        atteso(CAPI==['colmi','freddure','battute','indovinelli','pierino','famiglia','animali','dottore','lavoro','tecnologia','sport','feste','storielle','comici','palco','scioglilingua'] and cat.get('colmi',0)>=60, f"sedici capitoli chiari, nell'ordine dell'indice: {CAPI}")
        # catalogo e testi pubblicati: il file nel sito è quello costruito dal catalogo
        atteso(all(set(f['capitoli'])<=set(CAPI)-{'palco','scioglilingua'} for f in fv), 'nei volumi solo capitoli del libro')
        catal=[json.loads(r) for r in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','family','moduli','barzellette','catalogo','catalogo.jsonl'),encoding='utf-8')]
        atteso(len(catal)==11690 and sum(v['stato']=='nel libro' for v in catal)==len(el)-ncl and all(v['stato'] in ('nel libro','doppione','escluso','scartata') for v in catal)
               and all(v.get('doppione_di') for v in catal if v['stato']=='doppione') and all(v.get('motivo') for v in catal if v['stato'] in ('escluso','scartata'))
               and all(v.get('volume') and v.get('voto',0)>=3 for v in catal if v['stato']=='nel libro'), 'il catalogo: 11690 voci, ognuna nel libro (con voto e volume), doppione (di quale), esclusa o scartata (perché)')
        atteso(not any(v['stato']=='nel libro' and v['raccolta'] in ('contA','contB') for v in catal) and sum(v['stato']=='nel libro' and v['raccolta']=='attori' for v in catal)<=150 and sum(v['stato']=='nel libro' for v in catal if v['raccolta']=='proietti')==200 and cat.get('comici',0)>=200, 'seconda selezione: niente comici contemporanei, degli attori al massimo 150; le 200 «nello stile di Proietti» ci sono tutte')
        atteso(not any(v['stato']=='nel libro' and (v['eta']!='tutti' or re.search(r'carabinier|totti', v['testo'], re.I)) for v in catal), 'nel libro solo voci adatte a tutti: niente carabinieri, niente Totti')
        sp=[x for x in el if x.get('s')]; atteso(len(sp)>=600 and not any(x['c']=='comici' for x in sp), f'le spiegazioni ci sono ({len(sp)}), ma non per le battute «alla maniera dei comici»')
        # le prime 50 lette (10/12/2026) sono state tolte tutte, e i testi inventati o riscritti non ci sono più: ne controllo alcuni (tra le classiche)
        tutto=' | '.join(x['d']+' '+(x.get('r') or '') for x in cla)
        for via in ['Tuffarsi nello studio','Bella cintura','Più è nera','prendiamo un cane','Caro conte','poco pepe','piovono domande','Toc toc','chiedere scusa a tutti','al biliardo','Sette slitte','Chi sono?\n']:
            atteso(via not in tutto, f'tolta: «{via}»')
        for resta in ['Non capire un tubo.','Splash!','«Chi? Io?»','«Avanti il prossimo!»','Il pettine.','Trentatré trentini','Sopra la panca la capra campa','Perdere il treno per un pelo.','di Napoleone']:
            atteso(resta in tutto, f'c\'è la classica: «{resta}»')
        fonti=await E.evaluate(M+".fonti"); atteso(len(fonti)==13 and len({f['u'] for f in fonti})==13 and all(f['u'].startswith('https://') and f['n'] and f['g'] for f in fonti) and {f['u'].split('/')[2] for f in fonti}=={'www.focusjunior.it','www.nostrofiglio.it','it.wikiquote.org','it.wikipedia.org'} and [g for k,g in enumerate([f['g'] for f in fonti]) if k==0 or g!=fonti[k-1]['g']]==['Colmi','Freddure e battute','Pierino','Indovinelli','Scioglilingua','I grandi barzellettieri'], 'tredici collegamenti ai siti, divisi per genere: '+str(sorted({f['u'].split('/')[2] for f in fonti})))
        ss=await E.evaluate("[...document.querySelectorAll('#bzSiti a')].map(a=>[a.href,a.target,a.rel,Math.round(a.getBoundingClientRect().height)])")
        atteso(len(ss)==13 and [x[0] for x in ss]==[f['u'] for f in fonti] and all(x[1]=='_blank' and 'noopener' in x[2] and x[3]>=44 for x in ss) and await E.locator('#bzSiti .bz-sg').count()==6 and 'non li copiamo' in await E.inner_text('#bzSiti'), 'sotto il libro, in vista, l\'elenco dei siti: ogni voce è un collegamento diretto, grande abbastanza per il dito')
        atteso(len(CAPI)==len(set(CAPI)) and set(cat)==set(CAPI), 'ogni testo sta in un capitolo dell\'indice e nessun capitolo è vuoto: %s' % sorted(set(cat)^set(CAPI)))
        for c in CAPI: atteso(cat.get(c,0)>=15, f'capitolo {c}: almeno 15 testi ({cat.get(c,0)})')
        atteso(all(c['nome'].strip() and c['icona'].strip() for c in capi) and len({c['nome'] for c in capi})==len(capi), 'ogni capitolo ha nome (diverso dagli altri) e icona')
        norm=lambda t: re.sub(r'\W+',' ',t.lower()).strip()
        piano=lambda x: norm(x['d']+' '+x.get('r',''))
        atteso(len({piano(x) for x in el})==len(el), 'nessun doppione nei testi (testo normalizzato)')
        atteso(len({norm(x['d']) for x in cla})==len(cla), 'tra le classiche nessuna domanda ripetuta (testo normalizzato)')
        atteso(len({norm(x['d']) for x in el if not x.get('r')})==len([x for x in el if not x.get('r')]), 'nessun testo senza risposta ripetuto (lo stesso colmo può avere risposte diverse)')
        risp={}
        for x in el:
            if x.get('r'): risp.setdefault(norm(x['r']),[]).append(x['d'][:40])
        stesse={k:v for k,v in risp.items() if len(v)>1}
        atteso(not stesse, 'nessuna risposta usata due volte (stessa battuta con un\'altra domanda): %s' % stesse)
        atteso(all(x.get('r') is None or x['r'].strip()==x['r'] and x['r'] for x in el), 'nessuna risposta vuota o con spazi ai bordi')
        atteso(all(not x.get('r') for x in el if x['c']=='scioglilingua'), 'gli scioglilingua non hanno risposta')
        atteso(len(set(await E.evaluate(M+".elenco.map("+M+".chiave)")))==len(el), 'chiavi delle preferite tutte diverse')
        lunghe=[x['d'][:30] for x in el if len(x['d'])+len(x.get('r',''))>260]
        atteso(not lunghe, 'nessuna barzelletta oltre 260 caratteri: %s' % lunghe)
        atteso(all(x['d'].strip() and x['d']==x['d'].strip() for x in el), 'nessun testo vuoto o con spazi ai bordi')

        # ---- la barzelletta di oggi: c'è, ed è stabile nel giorno ----
        ig=await E.evaluate(M+".delGiorno()")
        oggi=await E.locator('.bz-oggi').inner_text()
        print('oggi:', oggi.replace('\n',' | ')[:110])
        atteso('La barzelletta di oggi' in oggi and el[ig]['d'].split('\n')[0] in oggi, 'la barzelletta di oggi c\'è')
        atteso(ig==await E.evaluate(M+".delGiorno(new Date())"), 'stesso giorno, stessa barzelletta')
        ng=len([x for x in el1 if x['c']!='comici'])  # la barzelletta del giorno: tra le classiche e il primo volume
        giri=await E.evaluate("(()=>{const s=new Set();for(let i=0;i<"+str(ng)+";i++){const d=new Date(2027,0,1+i);s.add("+M+".delGiorno(d))}return [...s]})()")
        atteso(len(giri)==ng and max(giri)<n1 and not any(el[i]['c']=='comici' for i in giri), f'in {ng} giorni di fila la barzelletta del giorno non si ripete ({len(giri)}), e non è mai una «alla maniera dei comici»')
        if el[ig].get('r'):
            atteso(el[ig]['r'] not in oggi, 'risposta di oggi coperta')
            await E.click('.bz-oggi button'); await E.wait_for_timeout(200)
            atteso(el[ig]['r'].split('\n')[0] in await E.locator('.bz-oggi').inner_text(), 'risposta di oggi scoperta al tocco')
        ria=await E.evaluate(M+".riassunto()"); print('riassunto:', ria, len(ria))
        atteso(ria.startswith('oggi: ') and len(ria)<=42 and '\n' not in ria, 'riassunto breve per i riquadri di Oggi')

        # ---- una categoria filtra; la risposta è coperta e compare al tocco ----
        # ---- l'indice: tutti i capitoli con icona, nome e numero; più Tutte e Preferite ----
        atteso(await num(E)==f'1 di {len(el)}' and 'Tutte' in await E.locator('.bz-capitolo').inner_text(), 'si parte da «Tutte»: '+await num(E))
        await E.click('[data-bz=indice]'); await E.wait_for_timeout(300)
        atteso(await E.locator('.bz-indice').count()==1 and await E.locator('.bz-foglio').count()==0, 'il tasto «Indice» apre l\'indice al posto del foglio')
        voci=await E.evaluate("[...document.querySelectorAll('.bz-indice [data-cat]')].map(b=>[b.dataset.cat,b.querySelector('span').firstChild.textContent.replace(/\u00ad/g,'').trim(),b.querySelector('small').textContent,b.querySelector('i').textContent.trim(),b.getAttribute('aria-pressed')])")
        atteso([v[0] for v in voci]==['tutte','pref']+CAPI, 'nell\'indice ci sono Tutte, Preferite e tutti i capitoli: %s' % [v[0] for v in voci])
        atteso('tradizione popolare' in await E.locator('.bz-indice').inner_text() and await E.locator('.bz-indice [data-bz="siti"]').count()==1, 'in fondo all\'indice: da dove vengono i testi e il tasto «Vai ai siti»')
        await E.click('.bz-indice [data-bz="siti"]'); await E.wait_for_timeout(900); r=await E.evaluate("(()=>{const c=document.querySelector('#bzSiti').getBoundingClientRect();return [Math.round(c.top),innerHeight]})()")
        atteso(await E.locator('.bz-foglio').count()==1 and 0<=r[0]<r[1]*.6 and not await E.evaluate(CHK), '«Vai ai siti» porta all\'elenco, in fondo alla pagina del libro: '+str(r)+' '+str(await E.evaluate(CHK)))
        await E.evaluate("scrollTo(0,0)"); await E.click('[data-bz=indice]'); await E.wait_for_timeout(300)
        attesi={'tutte':len(el),'pref':0,**cat}
        atteso(all(v[2]==str(attesi[v[0]]) for v in voci), 'ogni voce dell\'indice dice quante barzellette ha: %s' % [(v[0],v[2]) for v in voci if v[2]!=str(attesi[v[0]])])
        atteso(all(v[1].strip() and v[3] for v in voci) and [v[1] for v in voci][2:]==[c['nome'] for c in capi], 'ogni voce ha nome e icona')
        atteso([v[0] for v in voci if v[4]=='true']==['tutte'], 'aria-pressed sul capitolo aperto (Tutte)')
        await E.click('[data-bz=chiudi]'); await E.wait_for_timeout(300)
        atteso(await E.locator('.bz-foglio').count()==1 and await num(E)==f'1 di {len(el)}', '«Torna alla pagina» richiude l\'indice senza cambiare pagina')
        await capitolo(E,'colmi')
        colmi=[el[i] for i in await E.evaluate(M+".ordine('colmi')")]  # in pagina il capitolo è mescolato
        fila=[x for x in el if x['c']=='colmi']; atteso(len(colmi)==len(fila) and colmi!=fila and sorted(x['d'] for x in colmi)==sorted(x['d'] for x in fila), 'dentro il capitolo i testi sono mescolati, e ci sono tutti')
        # le ultime classiche aggiunte sono sparse tra quelle che c'erano all'apertura (i volumi scaricati dopo vanno in coda, mescolati)
        aper=[x for x in [el[i] for i in await E.evaluate(M+".ordine('colmi')") if i<n1]]; cl=[x for x in cla if x['c']=='colmi']
        nuovi=[i for i,x in enumerate(aper) if x in cl[-11:]]; atteso(min(nuovi)<len(aper)//2 and max(nuovi)>len(aper)//2, 'i testi aggiunti per ultimi sono sparsi nel capitolo, non in coda: %s' % nuovi)
        atteso(await E.evaluate(M+".ordine('colmi').join()")==await E.evaluate(M+".ordine('colmi').join()"), 'l\'ordine è sempre lo stesso')
        atteso(await E.locator('.bz-foglio').count()==1 and await E.locator('.bz-indice').count()==0, 'scelto il capitolo si torna al foglio')
        atteso(await num(E)==f'1 di {len(colmi)}', 'il capitolo Colmi filtra: '+await num(E))
        atteso('Colmi' in await E.locator('.bz-capitolo').inner_text() and 'COLMI' in (await E.locator('.bz-testa').inner_text()).upper(), 'il capitolo scelto è scritto sopra il foglio')
        await E.click('[data-bz=indice]'); await E.wait_for_timeout(300)
        atteso(await E.get_attribute('.bz-indice [data-cat=colmi]','aria-pressed')=='true' and await E.get_attribute('.bz-indice [data-cat=tutte]','aria-pressed')=='false', 'aria-pressed sul capitolo scelto')
        await E.click('[data-bz=chiudi]'); await E.wait_for_timeout(300)
        atteso(await testo(E)==colmi[0]['d'], 'prima pagina dei colmi')
        atteso(await E.locator('.bz-r').count()==0 and colmi[0]['r'] not in await E.locator('.bz-foglio').inner_text(), 'risposta coperta')
        atteso('Tocca per la risposta' in await E.locator('.bz-foglio').inner_text(), 'invito «Tocca per la risposta»')
        await E.click('.bz-d'); await E.wait_for_timeout(350)   # un tocco sul foglio
        atteso(await E.locator('.bz-r').count()==1 and await E.locator('.bz-r').inner_text()==colmi[0]['r'], 'la risposta compare toccando il foglio')
        px=await E.evaluate("[parseFloat(getComputedStyle(document.querySelector('.bz-d')).fontSize),parseFloat(getComputedStyle(document.querySelector('.bz-r')).fontSize)]")
        atteso(min(px)>=22, f'testo grande (almeno 22px): {px}')

        # ---- Avanti / Indietro, tasto della risposta, scorrimento col dito ----
        atteso(await E.locator('[data-bz=ind]').is_disabled(), 'alla prima pagina Indietro è spento')
        await E.click('[data-bz=av]'); await E.wait_for_timeout(400)
        atteso(await num(E)==f'2 di {len(colmi)}' and await testo(E)==colmi[1]['d'], 'Avanti cambia pagina')
        atteso(await E.locator('.bz-r').count()==0, 'nella pagina nuova la risposta è di nuovo coperta')
        await E.click('.bz-scopri'); await E.wait_for_timeout(350)
        atteso(await E.locator('.bz-r').inner_text()==colmi[1]['r'], 'la risposta compare anche dal tasto')
        await E.click('[data-bz=ind]'); await E.wait_for_timeout(400)
        atteso(await num(E)==f'1 di {len(colmi)}', 'Indietro torna alla pagina prima')
        pg=await E.evaluate('pagina')
        await striscia(E,300,120); atteso(await num(E)==f'2 di {len(colmi)}', 'scorrendo a sinistra si va avanti: '+await num(E))
        atteso(await E.locator('.bz-r').count()==0, 'lo scorrimento non scopre la risposta')
        await striscia(E,120,300); atteso(await num(E)==f'1 di {len(colmi)}', 'scorrendo a destra si torna indietro: '+await num(E))
        await striscia(E,200,225); atteso(await num(E)==f'1 di {len(colmi)}', 'uno spostamento piccolo non cambia pagina')
        atteso(pg==await E.evaluate('pagina') and not await E.evaluate("document.querySelector('#menu').classList.contains('aperto')"), 'scorrere sul foglio non apre il menu né cambia sezione')
        await capitolo(E,'scioglilingua'); nsci=len(await E.evaluate(M+".ordine('scioglilingua')"))
        for _ in range(nsci-1): await E.click('[data-bz=av]')
        await E.wait_for_timeout(350)
        atteso(await num(E)==f'{nsci} di {nsci}' and await E.locator('[data-bz=av]').is_disabled(), 'all\'ultima pagina Avanti è spento')
        prima=await num(E); await E.click('[data-bz=caso]'); await E.wait_for_timeout(350)
        atteso(await num(E)!=prima, '«A caso» apre un\'altra pagina')

        # ---- Pierino: domanda su più righe, risposta coperta ----
        await capitolo(E,'pierino')
        p0=el[(await E.evaluate(M+".ordine('pierino')"))[0]]
        atteso('Pierino' in await E.locator('.bz-capitolo').inner_text() and await E.locator('.bz-r').count()==0 and await E.locator('.bz-scopri').count()==(1 if p0.get('r') else 0), 'Pierino e la scuola: la risposta è coperta')

        # ---- 13/12/2026: Leonardo e Bertoldo archiviati (fuori dall'app, in ARCHIVIO.md); al loro posto le classiche da palcoscenico ----
        atteso(not [x for x in el if x['c'] in ('leonardo','bertoldo')] and 'Leonardo da Vinci scrive' not in tutto and 'Bertoldo' not in tutto, 'Leonardo e Bertoldo non sono più nel libro')
        arch=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','family','moduli','barzellette','ARCHIVIO.md'),encoding='utf-8').read()
        atteso('camminare sopra le pelli delli grand\'animali' in arch and 'Bertoldo: «Il pensiero.»' in arch and 'leonardo da vinci' not in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','family','moduli','barzellette.js'),encoding='utf-8').read().lower(), 'i due capitoli restano nell\'archivio dei sorgenti, non nell\'app')
        pal=[x for x in el if x['c']=='palco']
        atteso(len(pal)>=15 and all(x.get('r') for x in pal) and any(x['r']=='«Dai, vieni… salsa!»' for x in pal), f'le classiche da palcoscenico: {len(pal)}, ognuna con la battuta finale coperta')
        await capitolo(E,'palco'); fn=await E.locator('.bz-fonte').inner_text(); atteso('Bramieri' in fn and 'non copiate' in fn and not await E.evaluate(CHK), 'sotto le classiche da palcoscenico la nota: il genere dei grandi barzellettieri, non copiate dai loro libri')
        await capitolo(E,'colmi'); atteso(await E.locator('.bz-fonte').count()==0, 'nei capitoli della tradizione orale nessuna nota di fonte')

        # ---- scioglilingua: niente risposta da scoprire, ma l'invito a dirlo tre volte ----
        await capitolo(E,'scioglilingua')
        sci=[el[i] for i in await E.evaluate(M+".ordine('scioglilingua')")]
        atteso(await testo(E)==sci[0]['d'] and await E.locator('.bz-scopri').count()==0 and await E.locator('.bz-r').count()==0, 'scioglilingua senza risposta coperta')
        atteso('3 volte' in await E.locator('.bz-sfida').inner_text(), 'sotto lo scioglilingua c\'è «Prova a dirlo 3 volte…»')
        await E.click('.bz-d'); await E.wait_for_timeout(250)
        atteso(await testo(E)==sci[0]['d'] and await num(E)==f'1 di {len(sci)}', 'un tocco sul foglio dello scioglilingua non cambia niente')

        # ---- preferite: la stella salva, e resta dopo la riapertura (con il segnalibro) ----
        await capitolo(E,'freddure')
        for _ in range(3): await E.click('[data-bz=av]')
        await E.wait_for_timeout(350)
        animali=[el[i] for i in await E.evaluate(M+".ordine('freddure')")]; scelta=animali[3]
        atteso(await testo(E)==scelta['d'], 'quarta pagina delle freddure')
        await capitolo(E,'pref')
        atteso('preferite' in (await E.locator('.bz-foglio').inner_text()).lower() and await E.locator('[data-bz=racc]').is_disabled(), 'preferite vuote: pagina di invito')
        await capitolo(E,'freddure')
        for _ in range(3): await E.click('[data-bz=av]')
        await E.wait_for_timeout(350)
        atteso(await E.get_attribute('.bz-stella','aria-pressed')=='false' and bool(await E.get_attribute('.bz-stella','aria-label')), 'stella spenta, con etichetta')
        await E.click('.bz-stella'); await E.wait_for_timeout(700)
        k=await E.evaluate(M+".chiave("+json.dumps(scelta)+")")
        atteso(await E.evaluate("FM.datiModulo('barzellette').pref")==[k], 'la stella salva nelle preferite')
        atteso(await E.get_attribute('.bz-stella','aria-pressed')=='true', 'stella accesa')
        atteso(await num(E)==f'4 di {len(animali)}' and await testo(E)==scelta['d'], 'dopo il salvataggio si resta sulla stessa pagina: '+await num(E))
        atteso(set(await E.evaluate("Object.keys(FM.datiModulo('barzellette'))"))=={'pref'}, 'nei dati sincronizzati solo le preferite (il segnalibro resta sul telefono)')
        CHIAVI=await E.evaluate(M+".elenco.map("+M+".chiave)")
        visti_prima=set(await E.evaluate("Object.keys("+M+".visti())")); ord_prima=await E.evaluate(M+".ordine('freddure')")
        await E.wait_for_timeout(1200); await E.reload(); await E.wait_for_timeout(1800)
        await apri_libro(E)
        atteso(await E.locator('.bz-foglio').count()==1, 'il libro si riapre dopo il ricaricamento')
        ord_dopo=await E.evaluate(M+".ordine('freddure')"); prime=[CHIAVI[i] for i in ord_dopo[:len(ord_dopo)-len(visti_prima & {CHIAVI[i] for i in ord_dopo})]]
        atteso('Freddure' in await E.locator('.bz-capitolo').inner_text() and await num(E)==f'1 di {len(ord_dopo)}', 'riaprendo resta il capitolo, ma si riparte dalla prima pagina: '+await num(E))
        atteso(ord_dopo!=[i for i in ord_prima if i<n1] and sorted(ord_dopo)==sorted(i for i in ord_prima if i<n1), 'a ogni apertura (di nuovo col solo primo volume) il capitolo è rimescolato (stesse barzellette, ordine nuovo)')
        atteso(not (set(prime) & visti_prima) and all(CHIAVI[i] in visti_prima for i in ord_dopo[len(prime):]), 'prima quelle non lette di recente, in fondo quelle già lette')
        atteso(await E.evaluate("FM.moduli.barzellette.chiave(FM.moduli.barzellette.elenco[FM.moduli.barzellette.ordine('freddure')[0]])") not in visti_prima, 'la prima pagina non è una di quelle appena lette')
        for _ in range(3): await E.click('[data-bz=av]')
        await E.wait_for_timeout(350); atteso(await testo(E)==el[ord_dopo[3]]['d'], 'dentro la stessa apertura l\'ordine resta quello: quarta pagina')
        await capitolo(E,'pref'); await E.wait_for_timeout(2500)  # se la preferita sta in un volume non ancora scaricato, arriva ora
        atteso(await E.get_attribute('.bz-stella','aria-pressed')=='true', 'la stella resta dopo il ricaricamento')
        await E.click('[data-bz=indice]'); await E.wait_for_timeout(300)
        atteso(await E.locator('.bz-indice [data-cat=pref] small').inner_text()=='1', 'l\'indice conta la preferita')
        await capitolo(E,'pref')
        atteso(await num(E)=='1 di 1' and await testo(E)==scelta['d'], 'la preferita è nel capitolo ⭐ Preferite')
        await E.click('.bz-stella'); await E.wait_for_timeout(700)
        atteso(await E.evaluate("FM.datiModulo('barzellette').pref")==[], 'un secondo tocco sulla stella la toglie')
        await E.click('.bz-stella'); await E.wait_for_timeout(700)
        atteso(await E.evaluate("FM.datiModulo('barzellette').pref")==[k], 'e un altro la rimette')

        # ---- Raccontala alla famiglia: conferma (accettata dalla base), messaggio in chat, «Inviata ✓» ----
        prima=len(await E.evaluate("FM.messaggi()"))
        await E.click('[data-bz=racc]'); await E.wait_for_timeout(600)
        msgs=await E.evaluate("FM.messaggi().map(m=>m.x)")
        atteso(len(msgs)==prima+1 and scelta['d'] in msgs[-1] and scelta.get('r','') in msgs[-1], '«Raccontala» manda domanda e risposta nella chat: %s' % msgs[-1:])
        atteso('Inviata ✓' in await E.locator('[data-bz=racc]').inner_text() and await E.locator('[data-bz=racc]').is_disabled(), 'dopo l\'invio il tasto dice «Inviata ✓»')

        # ---- i tasti animati in cima alla pagina: di oggi, indice, a caso, preferite (con i numeri veri) ----
        await E.evaluate("window.scrollTo(0,0)")
        tt=await E.evaluate("[...document.querySelectorAll('#fmDis [data-vai]')].map(g=>g.getAttribute('aria-label')+'→'+g.dataset.vai+'→'+Math.round(g.getBoundingClientRect().width))"); print('tasti:', tt)
        atteso(len(tt)==4 and ('%d capitoli' % len(CAPI)) in tt[1] and ('%d in tutto' % len(el)) in tt[2] and all(int(x.split('→')[2])>=44 for x in tt), 'in cima quattro tasti: di oggi, indice, a caso, preferite: %s' % tt)
        TOC="(a)=>document.querySelector('#fmDis [data-vai=\"az:barzellette:'+a+'\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))"
        await E.evaluate(TOC,'indice'); await E.wait_for_timeout(600); atteso(await E.locator('.bz-indice').count()==1, 'tasto «indice»: apre l\'indice')
        prima=await E.evaluate("(document.querySelector('.bz-d')||{}).innerText||''"); await E.evaluate(TOC,'caso'); await E.wait_for_timeout(700)
        atteso(await E.locator('.bz-indice').count()==0 and await E.locator('.bz-d').count()==1, 'tasto «a caso»: torna al foglio con una barzelletta')
        await E.evaluate(TOC,'preferite'); await E.wait_for_timeout(700); atteso('Preferite' in await E.locator('.bz-capitolo').inner_text(), 'tasto «preferite»: apre le preferite')
        await capitolo(E,'tutte'); await E.evaluate("window.scrollTo(0,0)")
        # ---- impaginazione: niente esce di lato a 393, 375 e 320 punti, nell'indice, in ogni capitolo e sul testo più lungo ----
        lungo=max(range(len(el)), key=lambda i: len(el[i]['d'])+len(el[i].get('r','')))
        for W,H in [(393,852),(375,667),(320,568)]:
            await E.set_viewport_size({'width':W,'height':H}); await E.wait_for_timeout(300)
            # l'indice: tutte le voci dentro la pagina, tocchi da almeno 44 punti, nessun nome tagliato
            if not await E.locator('.bz-indice').count(): await E.click('[data-bz=indice]'); await E.wait_for_timeout(300)
            pr=await E.evaluate(CHK); atteso(not pr, f'impaginazione dell\'indice a {W} punti: {pr}')
            mis=await E.evaluate("[...document.querySelectorAll('.bz-indice [data-cat],.bz-indice [data-bz=chiudi]')].map(b=>{const r=b.getBoundingClientRect(),s=b.querySelector('span');return [b.dataset.cat||'chiudi',Math.round(r.left),Math.round(r.right),Math.round(r.height),b.scrollWidth-b.clientWidth,s?s.scrollWidth-s.clientWidth:0,s?Math.round(s.getBoundingClientRect().height):0]})")
            atteso(len(mis)==len(CAPI)+3, f'a {W} punti l\'indice ha tutte le voci ({len(mis)})')
            atteso(all(m[1]>=0 and m[2]<=W for m in mis), f'a {W} punti le voci dell\'indice stanno nella pagina: %s' % [m for m in mis if m[1]<0 or m[2]>W])
            atteso(all(m[3]>=44 for m in mis), f'a {W} punti ogni voce dell\'indice è alta almeno 44 punti: %s' % [m for m in mis if m[3]<44])
            atteso(all(m[4]<=1 and m[5]<=1 for m in mis), f'a {W} punti nessun nome esce dalla sua voce: %s' % [m for m in mis if m[4]>1 or m[5]>1])
            atteso(all(m[6]<=40 for m in mis), f'a {W} punti i nomi stanno in due righe al massimo: %s' % [m for m in mis if m[6]>40])
            alt=await E.evaluate("(()=>{const i=document.querySelector('.bz-indice').getBoundingClientRect(),n=document.querySelector('nav').getBoundingClientRect();return [Math.round(i.top),Math.round(i.bottom),Math.round(n.top),innerHeight,Math.round(document.documentElement.scrollHeight)]})()")
            print(W,'x',H,'| indice da',alt[0],'a',alt[1],'| barra in basso a',alt[2],'| da scorrere:',max(0,alt[1]-alt[2]),'punti')
            await E.screenshot(path=os.path.join(TMP, f'barzellette_indice_{W}.png'))
            if H>=660: atteso(alt[1]<=alt[2], f'a {W}x{H} l\'indice si vede tutto senza scorrere: {alt}')
            for c in ['tutte','pref']+CAPI:
                await capitolo(E,c)
                if await E.locator('.bz-scopri').count(): await E.click('.bz-scopri'); await E.wait_for_timeout(300)
                pr=await E.evaluate(CHK); atteso(not pr, f'impaginazione a {W} punti, capitolo {c}: {pr}')
            # la più lunga di tutte, con la risposta scoperta (o con l'invito dello scioglilingua)
            # ci si arriva dalle preferite (il capitolo ha centinaia di pagine): le preferite vere si rimettono dopo
            pref0=await E.evaluate("FM.datiModulo('barzellette').pref"); await E.evaluate("k=>FM.salvaModulo('barzellette',{pref:[k]})", CHIAVI[lungo]); await E.wait_for_timeout(500)
            await capitolo(E,'pref'); await E.wait_for_timeout(1500)
            if await E.locator('.bz-scopri').count(): await E.click('.bz-scopri'); await E.wait_for_timeout(300)
            atteso(await testo(E)==el[lungo]['d'], 'pagina della barzelletta più lunga')
            pr=await E.evaluate(CHK); larg=await E.evaluate("[document.querySelector('.bz-foglio').scrollWidth,document.querySelector('.bz-foglio').clientWidth,document.querySelector('.bz-capitolo').getBoundingClientRect().right,innerWidth,document.querySelector('.bz-capitolo').offsetHeight]")
            print(W,'| problemi:',pr,'| foglio',larg[0],'/',larg[1],'| altezza foglio', await E.evaluate("document.querySelector('.bz-foglio').offsetHeight"))
            atteso(not pr, f'impaginazione a {W} punti, barzelletta più lunga: {pr}')
            atteso(larg[0]<=larg[1]+1 and larg[2]<=larg[3]+1 and larg[4]>=44, f'a {W} punti il testo sta nel foglio e il tasto dell\'indice nella pagina: {larg}')
            px=await E.evaluate("parseFloat(getComputedStyle(document.querySelector('.bz-d')).fontSize)")
            atteso(px>=25, f'a {W} punti il testo della barzelletta resta a 25px: {px}')
            await E.screenshot(path=os.path.join(TMP, f'barzellette_{W}.png'), full_page=True)
            await E.evaluate("p=>FM.salvaModulo('barzellette',{pref:p})", pref0); await E.wait_for_timeout(400)
        # ---- nell'app di Marco: «Barzellette» sta anche nel menu laterale e si apre direttamente ----
        await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1500)
        await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.wait_for_timeout(400)
        voci=await R.evaluate("[...document.querySelectorAll('#fmMenuV button')].map(b=>b.innerText.trim()+(b.dataset.mod?' ['+b.dataset.mod+']':''))")
        atteso(any('Barzellette' in v and '[barzellette]' in v for v in voci) and not any('[zaino]' in v for v in voci), 'nel menu laterale di Marco c\'è «Barzellette»: '+str(voci))
        await R.evaluate("document.querySelector('#fmMenuV [data-mod=\"barzellette\"]').click()"); await R.wait_for_timeout(1500); await R.evaluate(M+".pronto()"); await R.wait_for_timeout(300)
        atteso(await R.locator('.bz-foglio').count()==1 and 'barzellette' in await R.evaluate("FM.suoni.registro()") and await R.evaluate("FM.moduli.barzellette.elenco.length")==n1, 'toccandola si apre il libro, con le classiche e il primo volume (e il suo suono)')
        pr=await R.evaluate(CHK); atteso(not pr, f'impaginazione del libro nell\'app di Marco: {pr}')
        # ---- nel menu di Marco, «Le mie app»: Carte, Calcio e Turni si usano anche qui, con i suoi dati (beta test finale) ----
        await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.wait_for_timeout(400)
        voci=await R.evaluate("[...document.querySelectorAll('#fmMenuV button')].map(b=>b.dataset.k+'|'+b.innerText.trim())"); titoli=await R.evaluate("[...document.querySelectorAll('#fmMenuV p')].map(p=>p.innerText.trim())")
        atteso(any(v.startswith('prova-carte|') and 'Carte' in v for v in voci) and any(v.startswith('prova-calcio|') and 'Calcio' in v for v in voci) and any('le mie app' in t.lower() for t in titoli) and not any('da verificare' in t.lower() for t in titoli) and any('regia' in t.lower() for t in titoli), 'menu di Marco a gruppi, con «Le mie app»: Barzellette, Carte, Calcio: '+str(titoli)+str([v for v in voci if 'prova' in v]))
        await R.evaluate("document.querySelector('#fmMenuV [data-k=\"prova-carte\"]').click()"); await R.wait_for_timeout(2500)
        atteso(await R.locator('#fmProva [data-s="gioca"]').count()==1 and 'Nuova partita' in await R.inner_text('#fmProva') and 'Prova di impaginazione' not in await R.inner_text('#fmCorpo'), 'toccando «Carte» si apre il segnapunti nell\'app di Marco, da usare (senza la scritta «Prova di impaginazione»)')
        pr=await R.evaluate(CHK); atteso(not pr, f'impaginazione delle Carte nell\'app di Marco: {pr}')
        await R.evaluate("document.querySelector('#fmProva [data-a=\"inizia\"]').click()"); await R.wait_for_timeout(700); atteso(await R.locator('.cg .cg-p').count()>=2, 'e il tavolo a tutto schermo parte anche da lì')
        await R.evaluate("(()=>{const f=document.querySelector('.cg-f [data-cg=\"chiudifoglio\"]'); if(f) f.click(); document.querySelector('.cg [data-cg=\"menu\"]').click(); document.querySelector('.cg [data-cg=\"butta\"]').click()})()"); await R.wait_for_timeout(600)
        await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.wait_for_timeout(300); await R.evaluate("document.querySelector('#fmMenuV [data-k=\"prova-calcio\"]').click()"); await R.wait_for_timeout(2500)
        atteso(await R.locator('#fmProva .ca').count()>=1, 'toccando «Calcio» si apre la pagina del calcio'); pr=await R.evaluate(CHK); atteso(not pr, f'impaginazione del Calcio nell\'app di Marco: {pr}')
        # anche qui il campo visto dall'alto: dentro il pannello di Family, fermo in alto mentre la pagina scorre; sparisce cambiando pagina
        cp=await R.evaluate("(()=>{const c=document.getElementById('caCampo'),F=document.getElementById('fmRegia');if(!c)return null;F.scrollTo(0,300);return [c.className,c.parentNode.id,getComputedStyle(c).position,F.classList.contains('ca-campo'),document.documentElement.classList.contains('ca-campo'),Math.round(c.querySelector('.erba').getBoundingClientRect().top),c.querySelector('.erba').getBoundingClientRect().height>=innerHeight-1,!!c.querySelector('svg circle')]})()")
        atteso(cp==['dentro','fmRegia','sticky',True,False,0,True,True], 'nell\'app di Marco il Calcio ha il campo dietro la pagina, dentro il pannello: '+str(cp))
        atteso('La tua squadra del cuore' in await R.inner_text('#fmProva'), 'e parte dalla scelta della squadra del cuore')
        await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.wait_for_timeout(300); await R.evaluate("document.querySelector('#fmMenuV [data-k=\"imp\"]').click()"); await R.wait_for_timeout(900)
        atteso(not await R.evaluate("!!document.getElementById('caCampo') || document.getElementById('fmRegia').classList.contains('ca-campo')"), 'cambiando pagina il campo sparisce')
        print('errori',eR,eE); await b.close()
asyncio.run(main())
