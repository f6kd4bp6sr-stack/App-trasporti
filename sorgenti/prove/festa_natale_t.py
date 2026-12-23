import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""La festa di Natale del biglietto: pagina staccata da Family. Il QR stampato porta lì con nome, firma e lettera dentro l'indirizzo;
la pagina non chiede niente alla rete, non usa niente di Family; fuochi, scritta e alla fine la lettera con «Buon Natale da …»."""
LETT="Cara Bice,\nquesta è una lettera di prova con accenti: è, à, ù.\n\nIl regalo te lo metto io sul telefono.\n\nTi voglio bene."
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); R,eR=await ctx(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("FM.impostaNome('b','Bice'); FM.impostaNome('a','Anna')"); await R.evaluate("(x)=>{FM.salvaLettera('b',x);FM.salvaLettera('a','Cara Anna, prova.')}", LETT)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=biglietti]'); await R.wait_for_timeout(700); await R.click('[data-apri=b]'); await R.wait_for_timeout(900)
        link=await R.evaluate("document.querySelector('[data-festa=b]').href"); print('link:', link[:70]+'…', len(link), 'caratteri')
        atteso('/festa/#N1.' in link and '/family/' not in link and 'FM1' not in link, 'il collegamento porta solo alla pagina della festa')
        chiave=await R.evaluate("FM.cfg().key"); token=await R.evaluate("FM.cfg().token"); gist=await R.evaluate("FM.cfg().gist")
        atteso(chiave not in link and token not in link and gist not in link, 'nel collegamento non ci sono chiave, token né spazio di famiglia')
        info=await R.evaluate("document.querySelector('[data-qrinfo=b]').textContent"); print('nota QR:', info); atteso('si legge bene' in info, 'la nota dice quanto è fitto il QR')
        await R.click('[data-qrgr=b]'); await R.wait_for_timeout(600); atteso(await R.evaluate("!!document.querySelector('.lt-grande svg')"), 'il QR si ingrandisce a tutto schermo per inquadrarlo'); await R.click('.lt-grande'); await R.wait_for_timeout(500)
        atteso(await R.evaluate("FM.firmaFesta('b')")=='papà' and await R.evaluate("FM.firmaFesta('a')")==await R.evaluate("FM.nome('r')"), 'firma: papà per tutti, il nome per due ingressi')
        print('impaginazione Biglietti:', await R.evaluate(CHK)); atteso(not await R.evaluate(CHK), 'la pagina Biglietti non esce di lato')
        # il QR sulla lettera da stampare si legge e dice proprio quel collegamento
        S=await (await b.new_context(viewport={'width':900,'height':1200})).new_page(); await S.goto(await R.evaluate("document.querySelector('[data-stampa=b]').href")); await S.wait_for_timeout(1000); await S.add_script_tag(path=os.path.join(QUI,'..','..','licenze','jsqr.js'))
        letto=await S.evaluate("""new Promise(ok=>{const sv=document.querySelector('.fms-qr svg'); if(!sv) return ok('nessun QR'); const x=new XMLSerializer().serializeToString(sv), im=new Image();
          im.onload=()=>{const c=document.createElement('canvas'); c.width=c.height=900; const k=c.getContext('2d'); k.fillStyle='#fff'; k.fillRect(0,0,900,900); k.drawImage(im,0,0,900,900); const d=k.getImageData(0,0,900,900); const r=jsQR(d.data,900,900); ok(r?r.data:'non letto')};
          im.onerror=()=>ok('immagine non caricata'); im.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(x)})""")
        atteso(letto==link, 'il QR della lettera da stampare, letto, è il collegamento della festa: '+letto[:60])
        st=await S.inner_text('#fogli'); atteso('Buon Natale da papà' in st and 'accenti: è, à, ù' in st and 'PER BICE' not in st.upper(), 'sulla lettera da stampare ci sono il testo e la firma; la scritta «Per …» in cima non c\'è più (21/12/2026)'); await S.close()
        # --- la pagina della festa, come la vede chi inquadra
        c=await b.new_context(viewport={'width':390,'height':844},has_touch=True); F=await c.new_page(); eF=[]; F.on('pageerror',lambda e:eF.append(str(e))); rq=[]; F.on('request',lambda r:rq.append(r.url))
        await F.goto(link); await F.wait_for_timeout(800)
        atteso('Bice' in await F.inner_text('#intro') and await F.evaluate("__festa.stato().attiva")==False, 'prima del tocco: il regalo e il nome')
        print('impaginazione festa:', await F.evaluate("document.documentElement.scrollWidth<=innerWidth+1"))
        await F.evaluate("document.getElementById('regalo').click()"); await F.wait_for_timeout(1500)
        s=await F.evaluate("JSON.stringify(__festa.stato())"); print('dopo il tocco:', s[:90]); atteso(await F.evaluate("__festa.stato().attiva && __festa.stato().stelle>40"), 'al tocco il regalo si apre in una manciata di scintille')
        # l'albero di Natale si costruisce un pezzo alla volta e finisce con la stella in punta; i fuochi sono pochi
        tp=await F.evaluate("__festa.stato().tempi"); a0=await F.evaluate("__festa.stato().albero"); print('albero a 1,5 s:', a0, '| tempi', tp)
        atteso('s0' in a0 and 'luci' not in a0 and 'punta' not in a0, 'dopo il tocco comincia a crescere l\'albero, senza ancora luci né stella: '+a0)
        await F.evaluate("__festa.avanti(4.4)"); await F.wait_for_timeout(700); a1=await F.evaluate("__festa.stato().albero"); atteso('s4' in a1 and 'luci' in a1 and 'punta' not in a1, 'poi i quattro palchi e le luci: '+a1)
        await F.evaluate("__festa.avanti(__festa.stato().tempi.albero-__festa.stato().orologio+.1)"); await F.wait_for_timeout(900); a2=await F.evaluate("__festa.stato().albero")
        atteso(all(x in a2 for x in ['palle','punta','accesa']), 'l\'albero finisce con le palline e la stella accesa in punta: '+a2)
        # la stella arriva in punta con un movimento di 1,35 s: si misura quando è ferma (misurata in volo dava un paio di punti in meno, e la prova falliva a tratti)
        await F.wait_for_function("()=>{const p=document.querySelector('#albero .punta polygon');if(!p)return false;const t=p.getBoundingClientRect().top,ferma=window.__pt!==undefined&&Math.abs(window.__pt-t)<.2;window.__pt=t;return ferma}",polling=250,timeout=6000)
        r=await F.evaluate("(()=>{const a=document.getElementById('albero').getBoundingClientRect(),p=document.querySelector('#albero .punta polygon').getBoundingClientRect();return [Math.round(a.left),Math.round(a.right),Math.round(a.bottom),Math.round(p.top),innerWidth,innerHeight]})()"); print('albero sullo schermo:', r)
        atteso(r[0]>=0 and r[1]<=r[4] and r[2]<=r[5] and r[3]>r[5]*.4, 'l\'albero sta tutto nello schermo, in basso, e lascia libero il cielo per la scritta: '+str(r))
        # 17/12/2026: albero più grande e più ricco (cinque palchi, perline, addobbi vari), senza «filter» che su iPhone lo faceva scattare; la Mole resta visibile
        g=await F.evaluate("(()=>{const A=document.getElementById('albero'),a=A.getBoundingClientRect(),q=s=>A.querySelectorAll(s).length;const m=[...document.querySelectorAll('#suolo .lucina')].map(x=>x.getBoundingClientRect()).filter(x=>x.width>4).sort((x,y)=>x.top-y.top)[0];return {h:a.height/innerHeight,palchi:q('.palco'),luci:q('.luce'),addobbi:q('.palla'),perle:q('.perle'),filtro:getComputedStyle(A).filter,vento:getComputedStyle(A.querySelector('.vento')).animationName,dond:getComputedStyle(A.querySelector('.dond')).animationName,pup:document.getElementById('pup').getBoundingClientRect().right<=innerWidth+2&&document.getElementById('pup').getBoundingClientRect().left>a.left+a.width*.6,sl:getComputedStyle(document.getElementById('slitta')).filter}})()"); print('albero nuovo:', g)
        atteso(g['h']>=.5 and g['palchi']==5 and g['luci']>=24 and g['addobbi']>=20 and g['perle']==4, 'albero grande (più di metà schermo), cinque palchi, luci, perline e addobbi')
        atteso(g['filtro']=='none' and g['sl']=='none' and g['vento']=='alVento' and g['dond']=='alDondola' and g['pup'], 'niente «filter» su albero e slitta; finito, l\'albero ondeggia e le palline dondolano; il pupazzo resta a destra, sullo schermo')
        mole=await F.evaluate("(()=>{const sv=document.getElementById('suolo'),pt=sv.createSVGPoint();pt.x=200;pt.y=100;const q=pt.matrixTransform(sv.getScreenCTM());const e=document.elementFromPoint(q.x,q.y);const a=document.getElementById('albero').getBoundingClientRect();return [Math.round(q.x),Math.round(a.left+a.width/2),sv.getAttribute('viewBox')]})()"); print('Mole a x =', mole)
        atteso(mole[0]-mole[1]>=90, 'la Mole sta a destra dell\'albero, non dietro: '+str(mole))
        atteso(tp['babbo']-tp['albero']<10, 'dopo l\'albero i fuochi durano pochi secondi: Babbo Natale arriva a %.1f s'%tp['babbo'])
        await F.screenshot(path=os.path.join(TMP,'fn_albero.png'))
        await F.screenshot(path=os.path.join(TMP,'fn_1.png'))
        # sul finale arriva Babbo Natale, lascia il dono, dal dono esce la busta, poi la lettera: i fuochi smettono e parte la canzone
        await F.evaluate("__festa.avanti(__festa.stato().tempi.babbo-__festa.stato().orologio+.1)"); await F.wait_for_timeout(1500); st=await F.evaluate("__festa.stato()"); print('finale:', {k:st[k] for k in ['babbo','dono','lettera']})
        atteso(st['babbo'] and await F.evaluate("!document.getElementById('slitta').hidden"), 'sul finale arriva la slitta di Babbo Natale')
        await F.screenshot(path=os.path.join(TMP,'fn_babbo.png'))
        visti={'dono':False,'busta':False}; avv=''
        for _ in range(300):
            st=await F.evaluate("__festa.stato()"); visti['dono']=visti['dono'] or st['dono']; visti['busta']=visti['busta'] or bool(st['busta'])
            avv=avv or (st['avviso'] if not st['lettera'] else '')
            if st['lettera']: break
            await F.wait_for_timeout(100)
        atteso(visti['dono'] and visti['busta'] and st['lettera'], 'Babbo Natale lascia il dono, esce la busta, poi compare la lettera: '+str(visti))
        atteso('Per il QR del tuo regalo' in avv and 'rivolgiti a papà' in avv, 'prima della lettera, in basso, la scritta «Per il QR del tuo regalo rivolgiti a …»: '+avv)
        await F.wait_for_timeout(1800); st=await F.evaluate("__festa.stato()"); print('con la lettera:', {k:st[k] for k in ['attiva','razzi','canzone','note','babbo']})
        atteso(not st['attiva'] and st['razzi']==0 and not st['babbo'], 'con la lettera i fuochi smettono')
        atteso(st['canzone']=='Jingle Bells' and st['note']>0, 'con la lettera parte la canzone di Natale (Jingle Bells)')
        await F.click('#canzone'); await F.wait_for_timeout(1500); st=await F.evaluate("__festa.stato()"); atteso(st['canzone']=='Tu scendi dalle stelle' and st['note']>0 and 'Tu scendi' in await F.inner_text('#canzone'), '🎵 cambia canzone e la nuova suona')
        atteso(await F.evaluate("!document.getElementById('rivedi')"), 'il tasto «Rivedi» non c\'è più')
        # 23/12/2026: con la lettera aperta 🔊 sta sotto il foglio, accanto alla canzone (in alto finiva sopra la carta e non si vedeva)
        q=await F.evaluate("(()=>{const r=e=>document.querySelector(e).getBoundingClientRect(),s=r('#suono'),f=r('#lettera article'),c=r('#canzone');return [s.top>=f.bottom,s.bottom<=innerHeight,Math.abs(s.top-c.top)<2,s.height>=44,s.left>=0&&s.right<=innerWidth]})()")
        atteso(all(q), 'il tasto del suono non sta sul foglio: è sotto, accanto alla canzone: '+str(q))
        await F.click('#suono'); await F.wait_for_timeout(200); await F.click('#suono'); await F.wait_for_timeout(300)
        cz=await F.evaluate("JSON.stringify(__festa.canzoni.map(c=>[c.n.reduce((s,x)=>s+x[1],0)-c.lev, c.acc.reduce((s,x)=>s+x[1],0)]))"); print('melodia e accordi (unità):', cz)
        atteso(cz=='[[155,156],[72,72],[192,192]]', 'melodie e accompagnamenti delle tre canzoni combaciano')
        t=await F.inner_text('#lettera'); print('lettera:', t.replace('\n',' | ')[:200])
        atteso('Per Bice'.upper() in t.upper() and 'accenti: è, à, ù' in t and 'Buon Natale da papà' in t, 'alla fine la lettera, con «Buon Natale da papà»')
        await F.screenshot(path=os.path.join(TMP,'fn_2.png'))
        fuori=[u for u in rq if '/festa/' not in u]; print('richieste fuori dalla pagina:', fuori); atteso(not fuori, 'la pagina della festa non chiede niente in rete e non carica niente di Family')
        atteso(await F.evaluate("typeof FM")=='undefined', 'nella pagina della festa Family non esiste')
        # firma con il nome
        await R.click('[data-firma=nome][data-per=b]'); await R.wait_for_timeout(500); await R.click('[data-canz="1"][data-per=b]'); await R.wait_for_timeout(700); link2=await R.evaluate("document.querySelector('[data-festa=b]').href")
        await F.goto('about:blank'); await F.goto(link2); await F.wait_for_timeout(600); await F.evaluate("document.getElementById('regalo').click()"); await F.wait_for_timeout(400); await F.click('#salta'); await F.wait_for_timeout(900)
        atteso(await F.evaluate("!document.getElementById('lAvviso').hidden && document.getElementById('lAvviso').textContent.includes('rivolgiti a ')"), 'con «Salta» la scritta del QR resta sotto la lettera')
        atteso(await F.evaluate("__festa.stato().lettera && !__festa.stato().babbo && document.getElementById('slitta').hidden"), '«Salta» porta subito alla lettera')
        atteso('accesa' in await F.evaluate("__festa.stato().albero"), 'saltando, dietro la lettera l\'albero è già tutto addobbato')
        nr=await R.evaluate("FM.nome('r')"); atteso(('Buon Natale da '+nr) in await F.inner_text('#lettera'), 'con l\'altra firma: «Buon Natale da <nome>»')
        await F.wait_for_timeout(900); atteso((await F.evaluate("__festa.stato()"))['canzone']=='Astro del ciel', 'la canzone scelta per quella persona è quella che parte')
        # iPhone vecchi (prima di iOS 16.4) non hanno DecompressionStream: la lettera compressa si apre lo stesso, con la decompressione scritta nella pagina
        V=await c.new_page(); await V.add_init_script("delete window.DecompressionStream"); await V.goto(link); await V.wait_for_timeout(700)
        atteso('/festa/#N1.' in link and await V.evaluate("typeof DecompressionStream")=='undefined' and 'Bice' in await V.inner_text('#intro') and 'accenti: è, à, ù' in await V.evaluate("document.getElementById('testo').textContent"), 'senza DecompressionStream la lettera compressa si legge lo stesso'); await V.close()
        # senza dati, con dati rovinati, con testo «pericoloso»
        for coda,cosa in [('', 'senza «#»'), ('#N1.questononvale', 'dati rovinati'), ('#N0.'+__import__('base64').urlsafe_b64encode(__import__('json').dumps({'n':'<img src=x onerror="window._x=1">','f':'<b>x</b>','x':'<script>window._x=1</script>'}).encode()).decode().rstrip('='), 'testo con codice')]:
            await F.goto('about:blank'); await F.goto('http://localhost:8766/festa/'+coda); await F.wait_for_timeout(600)
            ok=await F.evaluate("!window._x && !document.querySelector('#intro img, #lettera img, #lettera script, #lettera b') && !!document.getElementById('regalo')")
            atteso(ok, 'festa '+cosa+': si apre lo stesso, il testo resta testo')
        print('errori',eR,eF); await b.close()
asyncio.run(main())
