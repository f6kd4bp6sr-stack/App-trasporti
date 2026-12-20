import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio, importlib.util, pathlib
"""La ricerca per vie e corsi (10/12/2026). Tre pezzi: 1) fermate.py legge la via, il numero e il comune dalle descrizioni di GTT;
2) muoviti/fermate.json porta le vie; 3) in «Percorso» e in «Fermate vicine» si cerca «corso Francia», «via Nizza 230»."""
RAD=pathlib.Path(__file__).resolve().parents[2]
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
def lettura():
    sp=importlib.util.spec_from_file_location('fermate_py', RAD/'sorgenti'/'vicino'/'fermate.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    casi=[('C. POTENZA N.102 / A', [('corso','POTENZA')], 102, None), ('V. RUBINO N.79', [('via','RUBINO')], 79, None),
          ('C. POTENZA / V. PIANEZZA', [('corso','POTENZA'),('via','PIANEZZA')], 0, None),   # «Pianezza» qui è una via di Torino, non il comune
          ('C. FRANCIA / V. CASTAGNEVIZZA COLLEGNO', [('corso','FRANCIA'),('via','CASTAGNEVIZZA')], 0, 'Collegno'),
          ('STR. TORINO FRONTE N.9 PINO T.SESE', [('strada','TORINO')], 9, 'Pino Torinese'), ('V. NAPOLI PRIMA DI V. MILANO GRUGLIASCO', [('via','NAPOLI'),('via','MILANO')], 0, 'Grugliasco'),
          ('V.QUARTO DEI MILLE DOPO V. GIACOSA GRUGLIASCO', [('via','QUARTO DEI MILLE'),('via','GIACOSA')], 0, 'Grugliasco'), ('C. TARANTO N.69 DOPO V. TARTINI', [('corso','TARANTO'),('via','TARTINI')], 69, None),
          ('Viale Europa, 58', [('viale','EUROPA')], 58, None), ('LUNGO DORA FIRENZE FRONTE N.105', [('lungo Dora','FIRENZE')], 105, None), ('C. VITTORIO EMAN. II N.48 H', [('corso','VITTORIO EMANUELE II')], 48, None),
          ('STR. ANTICA DI COLLEGNO', [('strada','ANTICA DI COLLEGNO')], 0, None), ('C. SETTEMBRINI C. 20', [('corso','SETTEMBRINI')], 0, None), ('P.ZARA', [('piazza','ZARA')], 0, None),
          ('S.S.24 N.83 COLLEGNO', [('strada statale','24')], 83, 'Collegno'), ('PORTA NUOVA - M1 - STAZIONE', [], 0, None), ('SICCARDI - CITTADELLA - INAIL', [], 0, None), ('', [], 0, None)]
    for d,vv,civ,com in casi:
        r=m.leggi_via(d); atteso(r==(vv,civ,com), f'fermate.py legge «{d}»: {r}')
    nomi=[("D'AZEGLIO","d'Azeglio"),('G.LANZA','G. Lanza'),("CUORGNE'",'Cuorgnè'),('XX SETTEMBRE','XX Settembre'),('DEL DROSSO','del Drosso'),('REGINA MARGHERITA','Regina Margherita'),("DELL'ARSENALE","dell'Arsenale")]
    for a,b in nomi: atteso(m.bel_nome(a)==b, f'il nome scritto bene: {a} → {m.bel_nome(a)}')
    atteso(m.chiave_via('DELLE PRIMULE')==m.chiave_via('PRIMULE') and m.chiave_via('IV. NOVEMBRE')==m.chiave_via('IV NOVEMBRE'), 'la stessa via scritta in due modi ha la stessa chiave')
def dati():
    d=json.load(open(RAD/'muoviti'/'fermate.json', encoding='utf-8')); V=d.get('vie') or []; F=d['fermate']
    con=[f for f in F if len(f)>5]; num=[f for f in con if len(f)>6 and f[6]]
    atteso(len(V)>900 and all(isinstance(v,list) and len(v)==2 and re.match(r'^(via|viale|corso|strada|piazza|piazzale|piazzetta|largo|lungo|rondò|galleria|ponte|vicolo) ', v[0]) for v in V), f'fermate.json ha l\'elenco delle vie: {len(V)}')
    atteso(len(con)>=.8*len(F) and len(num)>=.25*len(F), f'quattro fermate su cinque hanno la via, una su tre anche il numero: {len(con)} e {len(num)} su {len(F)}')
    atteso(all(0<=f[5]<len(V) and (len(f)<7 or 0<=f[6]<10000) and (len(f)<8 or -1<=f[7]<len(V)) for f in con) and all(len(f) in (5,6,7,8) for f in F), 'gli indici delle vie sono tutti validi')
    atteso(['corso Francia','']in V and ['corso Francia','Collegno'] in V and ['corso Vittorio Emanuele II',''] in V and len({tuple(v) for v in V})==len(V), 'ci sono corso Francia (Torino e Collegno) e corso Vittorio Emanuele II, senza doppioni')
    atteso('GTT' in d['fonte'] and 'gtt.to.it' in d['fonte'], 'resta la fonte dei dati (GTT)')
async def main():
    global ctx
    ctx=ctx3
    lettura(); dati()
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'d'); await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(2200); await E.evaluate(VIA)
        # ---- il motore: leggere quello che si scrive ----
        L=lambda q: E.evaluate("(q)=>FM.vie.leggi(q)", q)
        atteso(await L('corso francia 120')=={'tipo':'corso','civ':120,'par':['francia']} and await L('C.so Vittorio Emanuele II, 40')=={'tipo':'corso','civ':40,'par':['vittorio','emanuele','ii']}, '«corso francia 120»: il tipo, il nome e il numero civico')
        atteso((await L('via 20 settembre'))['par']==['xx','settembre'] and (await L('via XX Settembre 12'))['civ']==12 and (await L('via'))['tipo']=='' and (await L('P.za Castello'))['tipo']=='piazza', '«20 settembre» vale «XX Settembre»; «p.za» è piazza; «via» da sola non è ancora una via')
        # ---- Percorso: cercare una via ----
        await E.evaluate("document.querySelector('#pcBox [data-k=\"da\"]').click()"); await E.wait_for_timeout(300)
        atteso('via o corso' in (await E.get_attribute('#pcCerca','placeholder')) and 'corso Francia' in await E.inner_text('#pcRis'), 'il campo dice che si può scrivere una fermata, una via o un corso, con un esempio')
        await E.evaluate("window._campo=document.querySelector('#pcCerca')"); await E.fill('#pcCerca','corso francia'); await E.wait_for_timeout(350)
        vie=await E.evaluate("[...document.querySelectorAll('#pcRis [data-pc=\"via\"]')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
        atteso(len(vie)==3 and 'Torino' in vie[0] and 'Collegno' in vie[1] and 'Rivoli' in vie[2] and all('fermate lungo il corso' in x for x in vie), 'cercando «corso francia» escono i tre corsi Francia (Torino, Collegno, Rivoli): '+str(vie))
        primo=await E.evaluate("document.querySelector('#pcRis').firstElementChild.dataset.pc+'|'+[...document.querySelectorAll('#pcRis [data-pc=\"luogo\"]')].map(b=>b.innerText.split('\\n')[0]).join(',')")
        atteso(primo.startswith('qui|') and 'Francia' in primo, 'sotto le vie ci sono anche le fermate che si chiamano così (Francia): '+primo)
        await E.evaluate("document.querySelectorAll('#pcRis [data-pc=\"via\"]')[1].click()"); await E.wait_for_timeout(300)
        t=await E.inner_text('#pcRis .pc-via'); righe=await E.evaluate("[...document.querySelectorAll('#pcRis [data-pc=\"luogo\"]')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
        atteso('corso Francia' in t and 'Collegno' in t and 'in ordine lungo il corso' in t and len(righe)>=8 and sum(1 for x in righe if 'incrocio' in x or 'n. ' in x)>=5, 'toccata una via: le sue fermate in ordine, ognuna con l\'incrocio o il numero: '+str(righe[:3]))
        atteso(await E.evaluate("document.querySelector('#pcCerca')===window._campo&&document.activeElement.id==='pcCerca'") and await E.locator('#pcRis [data-pc="vie"]').count()==1, 'il campo resta lo stesso, col cursore dentro; c\'è il tasto per tornare alle altre vie')
        await E.evaluate("document.querySelector('#pcRis [data-pc=\"vie\"]').click()"); await E.wait_for_timeout(250); atteso(await E.locator('#pcRis [data-pc="via"]').count()==3, '«Le altre vie con questo nome» torna all\'elenco')
        # con il numero civico: tra due fermate col numero noto
        await E.fill('#pcCerca','c.so vittorio emanuele 40'); await E.wait_for_timeout(350); t=await E.inner_text('#pcRis .pc-via'); st=await E.evaluate("[...document.querySelectorAll('#pcRis button.vicino')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
        atteso('corso Vittorio Emanuele II' in t and 'Il n. 40 è tra' in t and '39' in t and '48' in t and len(st)>=1 and all('⭐' in x for x in st) and 'Carlo Alberto' in st[0], 'una via sola si apre subito; col numero 40 dice tra quali fermate sta (n. 39 e n. 48) e le segna: '+t.replace('\n',' ')[:150]+' '+str(st))
        await E.fill('#pcCerca','corso francia 120'); await E.wait_for_timeout(300); await E.evaluate("document.querySelector('#pcRis [data-pc=\"via\"]').click()"); await E.wait_for_timeout(300); t=await E.inner_text('#pcRis .pc-via')
        atteso('conosco solo il n. 436' in t and 'lontano dal 120' in t and await E.locator('#pcRis button.vicino').count()==0, 'se del numero non si sa abbastanza lo dice, senza segnare fermate a caso: '+t.replace('\n',' ')[:170])
        await E.fill('#pcCerca','corso unione sovietica 300'); await E.wait_for_timeout(300); t=await E.inner_text('#pcRis .pc-via'); atteso('non conosco i numeri civici' in t, 'una via senza numeri nei dati: lo dice')
        # una via che GTT non scrive: si trova la fermata con quel nome
        await E.fill('#pcCerca','via po'); await E.wait_for_timeout(300); r=await E.evaluate("[...document.querySelectorAll('#pcRis [data-pc=\"luogo\"]')].map(b=>b.innerText.split('\\n')[0].trim())")
        atteso(await E.locator('#pcRis [data-pc="via"]').count()==0 and len(r)>=1 and r[0]=='Po', '«via po»: GTT non scrive la via, ma esce la fermata «Po»: '+str(r[:4]))
        await E.fill('#pcCerca','massimo d\'azeglio'); await E.wait_for_timeout(300); t=await E.inner_text('#pcRis'); atteso("corso d'Azeglio" in t, '«massimo d\'azeglio» trova «corso d\'Azeglio», come lo scrive GTT')
        await E.fill('#pcCerca','zzqq 12'); await E.wait_for_timeout(300); atteso('Nessuna fermata e nessuna via' in await E.inner_text('#pcRis'), 'niente con quel nome: lo dice')
        # scelta: partenza da una via, arrivo da un'altra, e il percorso si calcola
        await E.fill('#pcCerca','via nizza'); await E.wait_for_timeout(350); await E.evaluate("document.querySelector('#pcRis [data-pc=\"luogo\"]').click()"); await E.wait_for_timeout(600)
        atteso(await E.evaluate("document.activeElement&&document.activeElement.id")=='pcCerca' and (await E.evaluate("PERCORSO.stato().da"))!='', 'scelta la fermata dalla via, si passa all\'arrivo: '+str(await E.evaluate("PERCORSO.stato().da")))
        await E.fill('#pcCerca','corso giulio cesare 200'); await E.wait_for_timeout(350); st=await E.evaluate("[...document.querySelectorAll('#pcRis button.vicino')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
        atteso(len(st)==2 and 'n. 183' in st[0]+st[1] and 'n. 203' in st[0]+st[1], 'corso Giulio Cesare 200: segnate le due fermate tra cui sta (n. 183 e n. 203): '+str(st))
        await E.evaluate("document.querySelector('#pcRis button.vicino').click()"); await E.wait_for_timeout(1500); s=await E.evaluate("PERCORSO.stato()")
        atteso(s['da'] and s['a'] and await E.locator('#pcOpz [data-pc="opz"]').count()>=1 and not await E.evaluate(CHK), 'da via Nizza a corso Giulio Cesare: il percorso c\'è e la pagina è a posto: '+str(s)[:160])
        await E.set_viewport_size({'width':320,'height':640}); await E.evaluate("document.querySelector('#pcBox [data-k=\"a\"]').click()"); await E.wait_for_timeout(250); await E.fill('#pcCerca','corso regina 50'); await E.wait_for_timeout(350)
        atteso(await E.locator('#pcRis .pc-via').count()==1 and not await E.evaluate(CHK), 'su uno schermo stretto (320) l\'elenco della via sta nella pagina: '+str(await E.evaluate(CHK))); await E.set_viewport_size({'width':390,'height':844})
        await E.evaluate("document.querySelector('#pcBox [data-k=\"a\"]').click()"); await E.wait_for_timeout(250)
        # ---- Fermate vicine: la stessa ricerca ----
        # (12/12/2026) «Fermate vicine» e «Linee» sono una pagina sola, «🔍 Cerca», con la casella sempre in vista: niente lente da aprire
        await E.evaluate("window.scrollTo(0,0); [...document.querySelectorAll('.pgt button')].find(b=>/Cerca/.test(b.innerText)).click()"); await E.wait_for_timeout(1200); await E.evaluate(VIA)
        box="[...document.querySelectorAll('[data-vic=\"fermate\"]')].find(x=>x.getBoundingClientRect().width>0)"
        atteso(await E.evaluate("(()=>{const r=document.querySelector('#vcQ').getBoundingClientRect();return r.width>200&&r.top>0&&r.bottom<innerHeight/2})()") and await E.evaluate(box+".querySelector('[data-a=\"cerca\"]')===null"), 'la casella di ricerca è già in vista in cima alla pagina, senza lente')
        atteso('via o corso' in (await E.get_attribute('#vcQ','placeholder')) and 'linea' in (await E.get_attribute('#vcQ','placeholder')), 'in «Cerca» il campo dice: fermata, palina, via o corso, linea')
        await E.fill('#vcQ','v'); await E.wait_for_timeout(300); await E.evaluate("window.__q=document.activeElement")
        await E.fill('#vcQ','via nizza'); await E.wait_for_timeout(450)
        atteso(await E.evaluate("document.activeElement===window.__q&&window.__q.id==='vcQ'"), 'scrivendo nella ricerca la casella resta la stessa (su iPhone la tastiera non si chiude)'); nota=await E.evaluate(box+".querySelector('.vc-via')?.innerText||''"); carte=await E.evaluate("("+box+").querySelectorAll('.vc-card').length"); ind=await E.evaluate("[...("+box+").querySelectorAll('.vc-card .vc-t small')].map(x=>x.innerText)")
        atteso('via Nizza' in nota and 'in ordine' in nota and carte>=12 and sum(1 for x in ind if 'via Nizza' in x)>=10 and await E.evaluate("document.activeElement.id")=='vcQ', f'«via nizza»: le fermate lungo la via ({carte}), ognuna col suo indirizzo, e il cursore resta nel campo: '+str(ind[:2]))
        await E.fill('#vcQ','corso giulio cesare 200'); await E.wait_for_timeout(450); c2=await E.evaluate("[...("+box+").querySelectorAll('.vc-card .vc-t')].slice(0,2).map(x=>x.innerText.replace(/\\s+/g,' '))")
        atteso(len(c2)==2 and '183' in c2[0] and '203' in c2[1], 'con il numero, davanti le due fermate col numero più vicino (183 e 203): '+str(c2))
        await E.fill('#vcQ','via po'); await E.wait_for_timeout(450); c3=await E.evaluate("[...("+box+").querySelectorAll('.vc-card .vc-t b')].map(x=>x.innerText)"); atteso(len(c3)>=1 and all(' PO' in x or 'PO ' in x for x in c3[:2]), '«via po» qui trova le fermate che si chiamano Po: '+str(c3[:3]))
        await E.fill('#vcQ','472'); await E.wait_for_timeout(400); c4=await E.evaluate("[...("+box+").querySelectorAll('.vc-card .vc-t b')].map(x=>x.innerText)"); atteso(len(c4)>=1 and '472' in c4[0], 'il numero della fermata si cerca come prima: '+str(c4[:2]))
        await E.fill('#vcQ','zzqq'); await E.wait_for_timeout(400); atteso('Nessuna fermata e nessuna via' in await E.evaluate("("+box+").innerText") and not await E.evaluate(CHK), 'niente trovato: lo dice; pagina a posto')
        # ---- anche in Muoviti (stesso motore) ----
        atteso(await R.evaluate("typeof FM.vie.cerca")=='function', 'anche Muoviti ha la ricerca delle vie nel motore')
        print('errori',eR,eE); await b.close()
asyncio.run(main())
