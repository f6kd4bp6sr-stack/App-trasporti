import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
# Prova del «Libro delle barzellette» (sezione ⭐ angolo di b): dati, barzelletta del giorno, risposta coperta, pagine,
# categorie, preferite e segnalibro dopo la riapertura, «Raccontala alla famiglia», impaginazione a 320/375/393 punti.
import asyncio
M="FM.moduli.barzellette"
async def apri_libro(E):
    await E.evaluate("document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())")
    sez=await E.evaluate("sezioniAttive()")
    await E.evaluate("apri('%s')" % ('angolo' if 'angolo' in sez else sez[0])); await E.wait_for_timeout(900)
    if await E.locator('[data-sezmod=barzellette]').count(): await E.click('[data-sezmod=barzellette]'); await E.wait_for_timeout(900)
    return sez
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
        print('sezioni',sez,'| pagina:', await E.evaluate("document.querySelector('#main').innerText.slice(0,110).replace(/\\n/g,' | ')"))
        atteso(await E.locator('.bz-foglio').count()==1, 'il libro delle barzellette si apre nella sezione di b')

        # ---- i dati: quante, per categoria, doppioni, lunghezza ----
        el=await E.evaluate(M+".elenco")
        cat={}
        for x in el: cat[x['c']]=cat.get(x['c'],0)+1
        print('barzellette',len(el),'| per categoria',cat)
        atteso(len(el)>=90, 'almeno 90 barzellette')
        for c in ['colmi','indovinelli','animali','scuola','freddure','toctoc']: atteso(cat.get(c,0)>=12, f'categoria {c}: almeno 12')
        atteso(set(cat)=={'colmi','indovinelli','animali','scuola','freddure','toctoc'}, 'solo le sei categorie previste')
        piano=lambda x: re.sub(r'\W+',' ',(x['d']+' '+x.get('r','')).lower()).strip()
        atteso(len({piano(x) for x in el})==len(el), 'nessun doppione nei testi')
        atteso(len({x['d'] for x in el})==len(el), 'nessuna domanda ripetuta')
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
        giri=await E.evaluate("(()=>{const s=new Set();for(let i=0;i<"+str(len(el))+";i++){const d=new Date(2027,0,1+i);s.add("+M+".delGiorno(d))}return s.size})()")
        atteso(giri==len(el), f'in {len(el)} giorni di fila la barzelletta del giorno non si ripete ({giri})')
        if el[ig].get('r'):
            atteso(el[ig]['r'] not in oggi, 'risposta di oggi coperta')
            await E.click('.bz-oggi button'); await E.wait_for_timeout(200)
            atteso(el[ig]['r'].split('\n')[0] in await E.locator('.bz-oggi').inner_text(), 'risposta di oggi scoperta al tocco')
        ria=await E.evaluate(M+".riassunto()"); print('riassunto:', ria, len(ria))
        atteso(ria.startswith('oggi: ') and len(ria)<=42 and '\n' not in ria, 'riassunto breve per i riquadri di Oggi')

        # ---- una categoria filtra; la risposta è coperta e compare al tocco ----
        await E.click('.bz-cat [data-cat=colmi]'); await E.wait_for_timeout(300)
        colmi=[x for x in el if x['c']=='colmi']
        atteso(await num(E)==f'1 di {len(colmi)}', 'la categoria Colmi filtra: '+await num(E))
        atteso(await E.get_attribute('.bz-cat [data-cat=colmi]','aria-pressed')=='true' and await E.get_attribute('.bz-cat [data-cat=tutte]','aria-pressed')=='false', 'aria-pressed sulla categoria scelta')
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
        for _ in range(len(colmi)-1): await E.click('[data-bz=av]')
        await E.wait_for_timeout(350)
        atteso(await num(E)==f'{len(colmi)} di {len(colmi)}' and await E.locator('[data-bz=av]').is_disabled(), 'all\'ultima pagina Avanti è spento')
        prima=await num(E); await E.click('[data-bz=caso]'); await E.wait_for_timeout(350)
        atteso(await num(E)!=prima, '«A caso» apre un\'altra pagina')

        # ---- toc toc: domanda su più righe, risposta coperta ----
        await E.click('.bz-cat [data-cat=toctoc]'); await E.wait_for_timeout(300)
        atteso((await testo(E)).startswith('Toc toc!') and await E.locator('.bz-r').count()==0, 'toc toc con la risposta coperta')

        # ---- preferite: la stella salva, e resta dopo la riapertura (con il segnalibro) ----
        await E.click('.bz-cat [data-cat=animali]'); await E.wait_for_timeout(300)
        for _ in range(3): await E.click('[data-bz=av]')
        await E.wait_for_timeout(350)
        animali=[x for x in el if x['c']=='animali']; scelta=animali[3]
        atteso(await testo(E)==scelta['d'], 'quarta pagina degli animali')
        await E.click('.bz-cat [data-cat=pref]'); await E.wait_for_timeout(300)
        atteso('preferite' in (await E.locator('.bz-foglio').inner_text()).lower() and await E.locator('[data-bz=racc]').is_disabled(), 'preferite vuote: pagina di invito')
        await E.click('.bz-cat [data-cat=animali]'); await E.wait_for_timeout(300)
        for _ in range(3): await E.click('[data-bz=av]')
        await E.wait_for_timeout(350)
        atteso(await E.get_attribute('.bz-stella','aria-pressed')=='false' and bool(await E.get_attribute('.bz-stella','aria-label')), 'stella spenta, con etichetta')
        await E.click('.bz-stella'); await E.wait_for_timeout(700)
        k=await E.evaluate(M+".chiave("+json.dumps(scelta)+")")
        atteso(await E.evaluate("FM.datiModulo('barzellette').pref")==[k], 'la stella salva nelle preferite')
        atteso(await E.get_attribute('.bz-stella','aria-pressed')=='true', 'stella accesa')
        atteso(await num(E)==f'4 di {len(animali)}' and await testo(E)==scelta['d'], 'dopo il salvataggio si resta sulla stessa pagina: '+await num(E))
        atteso(set(await E.evaluate("Object.keys(FM.datiModulo('barzellette'))"))=={'pref'}, 'nei dati sincronizzati solo le preferite (il segnalibro resta sul telefono)')
        await E.wait_for_timeout(1200); await E.reload(); await E.wait_for_timeout(1800)
        await apri_libro(E)
        atteso(await E.locator('.bz-foglio').count()==1, 'il libro si riapre dopo il ricaricamento')
        atteso(await num(E)==f'4 di {len(animali)}' and await testo(E)==scelta['d'], 'il segnalibro riporta alla pagina lasciata: '+await num(E))
        atteso(await E.get_attribute('.bz-stella','aria-pressed')=='true', 'la stella resta dopo il ricaricamento')
        await E.click('.bz-cat [data-cat=pref]'); await E.wait_for_timeout(300)
        atteso(await num(E)=='1 di 1' and await testo(E)==scelta['d'], 'la preferita è nella categoria ⭐ Preferite')
        await E.click('.bz-stella'); await E.wait_for_timeout(700)
        atteso(await E.evaluate("FM.datiModulo('barzellette').pref")==[], 'un secondo tocco sulla stella la toglie')
        await E.click('.bz-stella'); await E.wait_for_timeout(700)
        atteso(await E.evaluate("FM.datiModulo('barzellette').pref")==[k], 'e un altro la rimette')

        # ---- Raccontala alla famiglia: conferma (accettata dalla base), messaggio in chat, «Inviata ✓» ----
        prima=len(await E.evaluate("FM.messaggi()"))
        await E.click('[data-bz=racc]'); await E.wait_for_timeout(600)
        msgs=await E.evaluate("FM.messaggi().map(m=>m.x)")
        atteso(len(msgs)==prima+1 and scelta['d'] in msgs[-1] and scelta['r'] in msgs[-1], '«Raccontala» manda domanda e risposta nella chat: %s' % msgs[-1:])
        atteso('Inviata ✓' in await E.locator('[data-bz=racc]').inner_text() and await E.locator('[data-bz=racc]').is_disabled(), 'dopo l\'invio il tasto dice «Inviata ✓»')

        # ---- impaginazione: niente esce di lato a 393, 375 e 320 punti, su ogni categoria e sul testo più lungo ----
        lungo=max(range(len(el)), key=lambda i: len(el[i]['d'])+len(el[i].get('r','')))
        for W,H in [(393,852),(375,667),(320,568)]:
            await E.set_viewport_size({'width':W,'height':H}); await E.wait_for_timeout(300)
            for c in ['tutte','colmi','indovinelli','animali','scuola','freddure','toctoc','pref']:
                await E.click(f'.bz-cat [data-cat={c}]'); await E.wait_for_timeout(250)
                if await E.locator('.bz-scopri').count(): await E.click('.bz-scopri'); await E.wait_for_timeout(300)
                pr=await E.evaluate(CHK); atteso(not pr, f'impaginazione a {W} punti, categoria {c}: {pr}')
            # la più lunga di tutte, con la risposta scoperta
            await E.click(f".bz-cat [data-cat={el[lungo]['c']}]"); await E.wait_for_timeout(200)
            for _ in range([i for i,x in enumerate(el) if x['c']==el[lungo]['c']].index(lungo)): await E.click('[data-bz=av]')
            await E.wait_for_timeout(350)
            if await E.locator('.bz-scopri').count(): await E.click('.bz-scopri'); await E.wait_for_timeout(300)
            atteso(await testo(E)==el[lungo]['d'], 'pagina della barzelletta più lunga')
            pr=await E.evaluate(CHK); larg=await E.evaluate("[document.querySelector('.bz-foglio').scrollWidth,document.querySelector('.bz-foglio').clientWidth,document.querySelector('.bz-cat').getBoundingClientRect().right,innerWidth]")
            print(W,'| problemi:',pr,'| foglio',larg[0],'/',larg[1],'| altezza foglio', await E.evaluate("document.querySelector('.bz-foglio').offsetHeight"))
            atteso(not pr, f'impaginazione a {W} punti, barzelletta più lunga: {pr}')
            atteso(larg[0]<=larg[1]+1 and larg[2]<=larg[3]+1, f'a {W} punti il testo sta nel foglio e la riga delle categorie nella pagina: {larg}')
            await E.screenshot(path=os.path.join(TMP, f'barzellette_{W}.png'), full_page=True)
        print('errori',eR,eE); await b.close()
asyncio.run(main())
