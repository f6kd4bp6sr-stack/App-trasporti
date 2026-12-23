import os
QUI=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(QUI, 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # la prova usa la chat: Regia dà il modulo «Messaggi»
exec(open(os.path.join(QUI, 'leggibile.py'), encoding='utf-8').read())
_c=open(os.path.join(QUI, 'calcio_t.py'), encoding='utf-8').read().split('\n'); exec('\n'.join(_c[2:_c.index('async def main():')]))  # i dati finti del calcio (espn)
import asyncio
"""Sfondi di pagina (11/12/2026): la città vista dall'alto sotto i trasporti, la carta da lettere sotto i messaggi, la pergamena sotto le Carte.
Nell'app personale un velo fermo sotto tutta la pagina, solo in quelle due pagine; chi ha scelto una sua foto tiene la foto.
Nell'app di Marco: la città dentro lo sfondo di Muoviti, la carta dentro il pannello di Family (ferma mentre la pagina scorre).
Dal pomeriggio dell'11/12/2026: gli sfondi si scelgono dalle Impostazioni (due per pagina, oppure nessuno), le schede sopra sono «a vetro»
e ogni scritta viene misurata: contrasto di almeno 4,5 (3 per le grandi), al chiaro e al buio, con tutti gli sfondi (leggibile.py)."""
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
SF="""(()=>{const c=document.getElementById('fmSf'),h=document.documentElement;return c?[c.dataset.t,c.parentNode===document.body,getComputedStyle(c).position,getComputedStyle(c).zIndex,
  h.classList.contains('sf-su'),h.classList.contains('sf-citta'),h.classList.contains('sf-carta'),!!c.querySelector('svg pattern'),Math.round(c.firstChild.getBoundingClientRect().height)>=innerHeight-1]:null})()"""
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'e',linee=['10','60']); await E.set_viewport_size({'width':393,'height':852}); await E.evaluate(VIA)
        # ---- app personale ----
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(500); atteso(await E.evaluate(SF) is None and not await E.evaluate("document.documentElement.classList.contains('sf-su')"), 'in «Oggi» nessuno sfondo di pagina')
        await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(900); s=await E.evaluate(SF)
        atteso(s==['citta',True,'fixed','-1',True,True,False,True,True], 'nei trasporti la città vista dall\'alto, ferma sotto tutta la pagina: '+str(s))
        atteso(await E.evaluate("getComputedStyle(document.body).backgroundColor")=='rgba(0, 0, 0, 0)' and await E.evaluate("(()=>{const c=document.querySelector('#main .card');return !c||/rgba|color\\(/.test(getComputedStyle(c).backgroundColor)})()"), 'la pagina lascia vedere lo sfondo e le schede sono un po\' trasparenti')
        for W,H in [(393,852),(320,568)]:
            await E.set_viewport_size({'width':W,'height':H}); await E.wait_for_timeout(300); pr=await E.evaluate(CHK); atteso(not pr, f'trasporti con lo sfondo a {W} px: {pr}')
        await E.set_viewport_size({'width':393,'height':852}); await E.screenshot(path=os.path.join(TMP,'sfondo_citta.png'))
        await E.evaluate("apri('messaggi')"); await E.wait_for_timeout(900); s=await E.evaluate(SF)
        atteso(s==['carta',True,'fixed','-1',True,False,True,False,True] and (await E.evaluate("getComputedStyle(document.querySelector('#fmSf .sf-c'),'::before').backgroundImage")).count('gradient')>=2, 'nei messaggi la carta da lettere con le righe: '+str(s))
        atteso(await E.locator('#fmSf').count()==1 and not await E.evaluate(CHK), 'un solo velo alla volta; impaginazione dei messaggi')
        await E.evaluate("FM.ui.messaggi(document.getElementById('main'))"); await E.wait_for_timeout(300); atteso(await E.locator('#fmSf').count()==1, 'ridisegnando la chat il velo resta uno')
        await E.screenshot(path=os.path.join(TMP,'sfondo_carta.png'))
        await E.evaluate("apri('calendario')"); await E.wait_for_timeout(600); atteso(await E.evaluate(SF) is None and await E.evaluate("document.documentElement.className.indexOf('sf-')")<0 and await E.evaluate("getComputedStyle(document.body).backgroundColor!=='rgba(0, 0, 0, 0)' || getComputedStyle(document.body).backgroundImage!=='none'"), 'cambiando pagina lo sfondo sparisce e la pagina torna com\'era')
        # al buio i colori seguono la pagina
        await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(600); await E.evaluate("document.documentElement.setAttribute('data-tema','scuro')"); await E.wait_for_timeout(200)
        fi=await E.evaluate("getComputedStyle(document.querySelector('#fmSf .sf-i')).fill"); print('isolati al buio:', fi); n=[float(x) for x in re.findall(r'[\d.]+', fi)][:3]; atteso(len(n)==3 and max(n)<(90 if max(n)>1 else .36), 'al buio anche la città è scura: '+fi)
        await E.evaluate("document.documentElement.removeAttribute('data-tema')")
        # chi ha scelto una sua foto come sfondo tiene la foto
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(300); await E.evaluate("document.documentElement.classList.add('con-sfondo')"); await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(600)
        atteso(await E.evaluate(SF) is None, 'con una foto scelta come sfondo, la foto resta'); await E.evaluate("document.documentElement.classList.remove('con-sfondo')")
        # ---- app di Marco ----
        await R.set_viewport_size({'width':393,'height':852}); await R.click('#fmTab [data-t=muoviti]'); await R.wait_for_timeout(900)
        atteso(await R.evaluate("!!document.querySelector('#mvSf .sf-c.citta svg pattern') && document.querySelectorAll('#mvSf .sf-c').length===1 && document.documentElement.classList.contains('mv-citta')"), 'Muoviti di Marco: la città dentro il suo sfondo')
        pr=await R.evaluate(CHK); atteso(not pr, f'Muoviti con la città: {pr}'); await R.screenshot(path=os.path.join(TMP,'sfondo_muoviti.png'))
        await R.evaluate("localStorage.setItem('mv-sfondo','cielo');mvSfondo()"); await R.wait_for_timeout(200); atteso(await R.evaluate("document.querySelectorAll('#mvSf .sf-c.citta').length")==1, 'cambiando colore la città resta, una sola')
        await R.evaluate("localStorage.setItem('mv-sfondo-foto','data:image/jpeg;base64,AAAA');localStorage.setItem('mv-sfondo','foto');mvSfondo()"); await R.wait_for_timeout(200)
        atteso(await R.evaluate("document.querySelectorAll('#mvSf .sf-c').length")==0 and not await R.evaluate("document.documentElement.classList.contains('mv-citta')"), 'con una foto sua, in Muoviti resta la foto')
        await R.evaluate("localStorage.removeItem('mv-sfondo-foto');localStorage.setItem('mv-sfondo','bianco');mvSfondo()"); await R.wait_for_timeout(200)
        await R.click('#fmTab [data-t=messaggi]'); await R.wait_for_timeout(900)
        c=await R.evaluate("(()=>{const c=document.getElementById('fmSf'),F=document.getElementById('fmRegia');if(!c)return null;F.scrollTo(0,200);return [c.dataset.t,c.className,c.parentNode.id,getComputedStyle(c).position,F.classList.contains('sf-carta'),document.documentElement.classList.contains('sf-su'),Math.round(c.firstChild.getBoundingClientRect().top)]})()")
        atteso(c==['carta','dentro','fmRegia','sticky',True,False,0], 'Messaggi di Marco: la carta dentro il pannello, ferma in alto: '+str(c)); pr=await R.evaluate(CHK); atteso(not pr, f'Messaggi di Marco con la carta: {pr}')
        await R.click('#fmTab [data-t=oggi]'); await R.wait_for_timeout(700); atteso(not await R.evaluate("!!document.getElementById('fmSf') || /sf-/.test(document.getElementById('fmRegia').className)"), 'in «Oggi» di Marco niente carta')
        # le Carte («Le mie app» di Marco): la pergamena dentro il pannello; poi i messaggi rimettono la carta, senza che la pergamena di prima la porti via
        await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.wait_for_timeout(300); await R.evaluate("document.querySelector('#fmMenuV [data-k=\"prova-carte\"]').click()"); await R.wait_for_timeout(1200)
        c=await R.evaluate("(()=>{const c=document.getElementById('fmSf'),F=document.getElementById('fmRegia');return c?[c.dataset.t,c.className,c.parentNode.id,F.classList.contains('sf-pergamena'),!!c.querySelector('svg circle')]:null})()")
        atteso(c==['pergamena','dentro','fmRegia',True,True], 'Carte di Marco: la pergamena dentro il pannello: '+str(c)); pr=await R.evaluate(CHK); atteso(not pr, f'Carte di Marco con la pergamena: {pr}')
        await R.click('#fmTab [data-t=messaggi]'); await R.wait_for_timeout(900); atteso(await R.evaluate("(document.getElementById('fmSf')||{dataset:{}}).dataset.t")=='carta' and await R.evaluate("document.getElementById('fmRegia').classList.contains('sf-carta') && !document.getElementById('fmRegia').classList.contains('sf-pergamena')"), 'dalle Carte ai Messaggi: resta la carta da lettere')
        await R.click('#fmTab [data-t=oggi]'); await R.wait_for_timeout(700); atteso(not await R.evaluate("!!document.getElementById('fmSf')"), 'e in «Oggi» niente')
        # ---- la scelta dalle Impostazioni e la verifica della lettura (app personale f: ha anche Carte e Calcio) ----
        F,eF=await entra(b,R,'f'); await F._c.route(re.compile(r'https://(site\.api\.espn\.com|a\.espncdn\.com)/.*'), espn); await F.set_viewport_size({'width':393,'height':852}); await F.evaluate(VIA)
        await F.evaluate("apri('imp')"); await F.wait_for_timeout(700); t=(await F.inner_text('#sfScheda')).replace('\n',' ')
        atteso(all(x in t for x in ['Sfondi delle pagine','Muoviti','Città','Binari','Messaggi','Carta da lettere','Fumetti','Carte','Pergamena','Tappeto verde','Calcio','Campo','Solo le righe']) and t.count('Nessuno')==4, 'Impostazioni: la scheda degli sfondi, con due scelte e «Nessuno» per ogni pagina: '+t[:120])
        atteso(await F.evaluate("[...document.querySelectorAll('#sfScheda [aria-pressed=true]')].map(b=>b.dataset.sf).join(' ')")=='trasporti:citta messaggi:carta carte:pergamena calcio:campo', 'senza toccare niente valgono gli sfondi di prima')
        atteso(await F.evaluate("[...document.querySelectorAll('#sfScheda button')].every(b=>{const r=b.getBoundingClientRect();return r.height>=36&&r.width>=36})") and not await F.evaluate(CHK), 'i tasti della scheda sono comodi; impaginazione')
        await E.evaluate("apri('imp')"); await E.wait_for_timeout(600); te=await E.inner_text('#sfScheda'); atteso('Muoviti' in te and 'Messaggi' in te and 'Carte' not in te and 'Tappeto' not in te, 'chi non ha le Carte non vede la riga delle Carte')
        await F.click('[data-sf="trasporti:binari"]'); await F.wait_for_timeout(250); await F.click('[data-sf="messaggi:no"]'); await F.wait_for_timeout(250)
        atteso(await F.evaluate("JSON.parse(localStorage.getItem('fm-sfondi')).trasporti")=='binari' and await F.evaluate("[...document.querySelectorAll('#sfScheda [aria-pressed=true]')].map(b=>b.dataset.sf).join(' ')")=='trasporti:binari messaggi:no carte:pergamena calcio:campo', 'la scelta si vede subito nella scheda e resta sul telefono')
        await F.evaluate("apri('trasporti')"); await F.wait_for_timeout(700); atteso(await F.evaluate("(document.getElementById('fmSf')||{dataset:{}}).dataset.t")=='binari' and await F.evaluate("document.documentElement.classList.contains('sf-binari')"), 'Muoviti: i binari al posto della città')
        await F.evaluate("apri('messaggi')"); await F.wait_for_timeout(700); atteso(await F.evaluate(SF) is None and not await F.evaluate("document.documentElement.classList.contains('sf-su')"), 'Messaggi con «Nessuno»: niente sfondo, pagina com\'era')
        await F.reload(); await F.wait_for_timeout(2500); await F.evaluate(VIA); await F.evaluate("apri('trasporti')"); await F.wait_for_timeout(700); atteso(await F.evaluate("(document.getElementById('fmSf')||{dataset:{}}).dataset.t")=='binari', 'riaprendo l\'app la scelta è rimasta')
        # i colori leggibili ricavati dal colore della persona
        L=await F.evaluate("FM.leggibili('#ff5fa2')"); atteso(contrasto([int(L['p'][i:i+2],16) for i in (1,3,5)],[255,255,255])>=4.5 and contrasto([int(L['ts'][i:i+2],16) for i in (1,3,5)],[28,28,30])>=4.5, 'dal colore scelto: un pieno che regge la scritta bianca e una scritta che si legge al buio: '+str(L))
        atteso(await F.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--fm-acc-p').trim().length")==7, 'l\'app usa il colore leggibile per tasti e scritte')
        # la lettura: ogni scritta, con ogni sfondo, al chiaro e al buio (e senza sfondi)
        async def squadra():
            if await F.locator('[data-tifo="110"]').count(): await F.click('[data-tifo="110"]'); await F.wait_for_timeout(1800)
        PAG=[('oggi',"apri('casa')",None),('trasporti',"apri('trasporti')",None),('messaggi',"apri('messaggi')",None),('carte',"apriAmpliamento('mio','carte')",None),('calcio',"apriAmpliamento('mio','calcio')",squadra),('impostazioni',"apri('imp')",None)]
        for nome,S in [('primi',{'trasporti':'citta','messaggi':'carta','carte':'pergamena','calcio':'campo'}),('secondi',{'trasporti':'binari','messaggi':'fumetti','carte':'tappeto','calcio':'campetto'}),('nessuno',{'trasporti':'no','messaggi':'no','carte':'no','calcio':'no'})]:
            await F.evaluate("(s)=>{for(const k in s)FM.sfondi.scegli(k,s[k])}",S)
            for tema in ('chiaro','scuro'):
                await F.evaluate("(t)=>{FM.profilo({pref:Object.assign({},(FM.mio().prof||{}).pref||{},{tema:t})});document.documentElement.setAttribute('data-tema',t)}", tema); mis=0; male=[]
                for pg,ap,dopo in PAG:
                    await F.evaluate(ap); await F.wait_for_timeout(900); await F.evaluate(VIA)
                    if dopo: await dopo()
                    for sy in (0,480):
                        await F.evaluate(f"window.scrollTo(0,{sy})"); await F.wait_for_timeout(200); n,m=await leggibile(F); mis+=n; male+=[[pg]+x for x in m]
                    await F.evaluate("window.scrollTo(0,0)")
                    if nome!='nessuno' and pg in S:
                        tp=await F.evaluate("(document.getElementById('fmSf')||{dataset:{}}).dataset.t||(document.getElementById('caCampo')?'campo':'')"); atteso(tp==S[pg], f'{pg}: lo sfondo scelto è «{S[pg]}»: {tp}')
                        pr=await F.evaluate(CHK); atteso(not pr, f'{pg} con «{S[pg]}» ({tema}): impaginazione {pr}')
                    if nome=='nessuno' and pg in S: atteso(not await F.evaluate("!!document.getElementById('fmSf')||!!document.getElementById('caCampo')"), f'{pg}: con «Nessuno» nessuno sfondo')
                print(f'lettura · sfondi {nome:8} {tema:6}: {mis} scritte misurate, sotto la soglia {len(male)}', male[:5])
                atteso(mis>200 and not male, f'lettura con gli sfondi «{nome}» al {tema}: ogni scritta ha contrasto sufficiente: {male[:6]}')
        await F.evaluate("(t)=>{FM.profilo({pref:Object.assign({},(FM.mio().prof||{}).pref||{},{tema:t})});document.documentElement.setAttribute('data-tema',t)}", 'chiaro'); await F.evaluate("localStorage.removeItem('fm-sfondi')")
        # schede «a vetro» sopra lo sfondo
        await F.evaluate("apri('trasporti')"); await F.wait_for_timeout(700); v=await F.evaluate("(()=>{const c=document.querySelector('#main .card'),s=getComputedStyle(c);return [(s.backdropFilter||s.webkitBackdropFilter||'').includes('blur'),/rgba|color\\(/.test(s.backgroundColor),s.borderTopWidth]})()")
        atteso(v==[True,True,'1px'], 'sopra lo sfondo le schede sono a vetro, con il filo di bordo: '+str(v))
        # app di Marco: la scheda c'è (tutte le pagine), la scelta vale per Muoviti e per il pannello
        await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.wait_for_timeout(300); await R.evaluate("document.querySelector('#fmMenuV [data-k=\"imp\"]').click()"); await R.wait_for_timeout(800)
        tm=(await R.inner_text('#sfScheda')).replace('\n',' '); atteso(all(x in tm for x in ['Muoviti','Messaggi','Carte','Calcio']) and not await R.evaluate(CHK), 'app di Marco: la scheda degli sfondi con tutte e quattro le pagine')
        await R.click('[data-sf="trasporti:binari"]'); await R.wait_for_timeout(300); atteso(await R.evaluate("[...document.querySelectorAll('#mvSf .sf-c')].map(x=>x.className).join()")=='sf-c binari', 'Marco sceglie i binari: lo sfondo di Muoviti cambia subito')
        await R.click('[data-sf="trasporti:no"]'); await R.wait_for_timeout(300); atteso(await R.evaluate("document.querySelectorAll('#mvSf .sf-c').length")==0 and not await R.evaluate("document.documentElement.classList.contains('mv-citta')"), 'e con «Nessuno» sparisce')
        await R.click('[data-sf="messaggi:fumetti"]'); await R.wait_for_timeout(300); await R.click('#fmTab [data-t=messaggi]'); await R.wait_for_timeout(800); atteso(await R.evaluate("(document.getElementById('fmSf')||{dataset:{}}).dataset.t")=='fumetti', 'Messaggi di Marco: i fumetti')
        n,m=await leggibile(R, radici=('#fmCorpo',)); atteso(n>3 and not m, f'Messaggi di Marco con lo sfondo: scritte leggibili: {m[:5]}')
        await R.evaluate("localStorage.removeItem('fm-sfondi')")
        print('errori',eR,eE,eF); await b.close()
asyncio.run(main())
