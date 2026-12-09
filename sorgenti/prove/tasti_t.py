import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""Tasti funzione animati in cima a ogni pagina (FM_DISEGNI.tasti): ci sono in tutte le sezioni, sono abbastanza grandi,
portano i dati veri e ognuno fa quello che dice. (I tasti di Calcio e Barzellette sono provati in calcio_t e barzellette_t.)"""
TOCCA="(v)=>{const g=[...document.querySelectorAll('#fmDis [data-vai], #pager .dis [data-vai]')].find(x=>x.dataset.vai===v&&x.getBoundingClientRect().width>0); if(!g) return false; g.dispatchEvent(new MouseEvent('click',{bubbles:true})); return true}"
TASTI="(sel)=>[...document.querySelectorAll(sel+' [data-vai]')].filter(g=>g.getBoundingClientRect().width>0).map(g=>{const r=g.getBoundingClientRect();return {v:g.dataset.vai,l:g.getAttribute('aria-label'),w:Math.round(r.width),h:Math.round(r.height),ruolo:g.getAttribute('role'),tab:g.getAttribute('tabindex')}})"
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
async def tasti(E, sel='#fmDis'): return await E.evaluate(TASTI, sel)
async def controlla(E, dove, quanti, sel='#fmDis'):
    t=await tasti(E, sel); print(dove+':', ' | '.join(x['l'] for x in t))
    atteso(len(t)==quanti, f'{dove}: {quanti} tasti in cima alla pagina (trovati {len(t)})')
    atteso(all(x['w']>=44 and x['h']>=44 and x['ruolo']=='button' and x['tab']=='0' for x in t), f'{dove}: tasti da almeno 44 punti, raggiungibili anche da tastiera: {[(x["w"],x["h"]) for x in t]}')
    pr=await E.evaluate(CHK); atteso(not pr, f'{dove}: impaginazione: {pr}')
    return t
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'e'); B,eB=await entra(b,R,'b')
        # un messaggio di un altro: sul tasto «messaggi» di Oggi compare il numero dei nuovi
        await B.evaluate("FM.invia('Ciao a tutti <b>!')"); await B.evaluate("FM.sync()"); await B.wait_for_timeout(900); await E.evaluate("FM.sync()"); await E.wait_for_timeout(900)
        # ---- Oggi ----
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(900); await E.evaluate(VIA)
        t=await controlla(E,'Oggi',4)
        atteso([x['v'] for x in t][:3]==['fermate','messaggi','calendario'] and '1 nuovo' in t[1]['l'], 'Oggi: fermate, messaggi (con il numero dei nuovi), calendario: '+t[1]['l'])
        atteso(await E.evaluate("!!document.querySelector('#fmDis animate, #fmDis animateTransform')") and not await E.evaluate("!!document.querySelector('#fmDis b, #fmDis script')"), 'i tasti sono animati, e i testi dei dati restano testo')
        await E.evaluate(TOCCA,'calendario'); await E.wait_for_timeout(700); atteso(await E.evaluate("pagina")=='calendario', 'Oggi: il tasto calendario porta al calendario')
        # ---- Calendario ----
        t=await controlla(E,'Calendario',4)
        await E.evaluate(TOCCA,'fx:click:.cal-tab [data-pag="1"]'); await E.wait_for_timeout(500); atteso(await E.locator('#fmEn').count()==1 and await E.locator('.cal-tab .on').inner_text()!='', 'Calendario: «nuovo» apre il modulo del nuovo appuntamento')
        await E.fill('#fmEn','Pizza <i>x</i>'); await E.evaluate("(()=>{const d=new Date(Date.now()+26*3600000),p=n=>String(n).padStart(2,'0');document.getElementById('fmCq').value=d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+'T20:30'})()")
        await E.click('[data-a=nuovo]'); await E.wait_for_timeout(900); t=await tasti(E); print('dopo il nuovo appuntamento:', t[1]['l'])
        atteso('20:30' in t[1]['l'] and 'Pizza' in t[1]['l'] and not await E.evaluate("!!document.querySelector('#fmDis i')"), 'Calendario: il tasto «prossimo» porta il nuovo appuntamento (titolo come testo): '+t[1]['l'])
        # ---- Messaggi ----
        await E.evaluate("apri('messaggi')"); await E.wait_for_timeout(900); t=await controlla(E,'Messaggi',4)
        await E.evaluate(TOCCA,'fx:click:[data-a="formProp"]'); await E.wait_for_timeout(600); atteso(await E.locator('.prform #fmPq').count()==1, 'Messaggi: «proponi» apre il modulo della proposta')
        await E.evaluate("document.querySelector('[data-a=formChiudi]').click()"); await E.wait_for_timeout(300)
        await E.evaluate(TOCCA,'fx:click:[data-a="formSond"]'); await E.wait_for_timeout(600); atteso(await E.locator('.prform #fmSq').count()==1, 'Messaggi: «sondaggio» apre il modulo della domanda')
        await E.evaluate("document.querySelector('[data-a=formChiudi]').click()"); await E.wait_for_timeout(300)
        await E.evaluate(TOCCA,'fx:focus:#fmTxt'); await E.wait_for_timeout(500); atteso(await E.evaluate("document.activeElement&&document.activeElement.id")=='fmTxt', 'Messaggi: «scrivi» mette il cursore nel campo')
        # ---- Turni (ampliamento senza tasti propri: usa i comandi della sua pagina) ----
        await E.evaluate("document.activeElement&&document.activeElement.blur()"); await E.evaluate("apriAmpliamento('mio','turni')"); await E.wait_for_timeout(1500); await E.evaluate(VIA); t=await controlla(E,'Turni',4)
        await E.evaluate(TOCCA,'fx:click:.tu-tabs [data-pag="2"]'); await E.wait_for_timeout(700); atteso('Contratto' in await E.locator('.tu-tabs .on').inner_text(), 'Turni: «contratto» apre la pagina del contratto')
        await E.evaluate(TOCCA,'fx:click:.tu-tabs [data-pag="1"]'); await E.wait_for_timeout(700); atteso('Mese' in await E.locator('.tu-tabs .on').inner_text(), 'Turni: «mese» apre le ore del mese')
        # ---- i mezzi: un gruppo di tasti per ogni pagina ----
        await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(1200); await E.evaluate(VIA); n=await E.evaluate("linee().length")
        for i,(nome,q) in enumerate([('linea',4)]*n+[('metro',4),('fermate vicine',4),('linee',3)]):
            await E.evaluate(f"(()=>{{const P=document.getElementById('pager');P.scrollTo({{left:{i}*P.clientWidth}})}})()"); await E.wait_for_timeout(1100)
            t=await controlla(E,f'Mezzi · {nome}',q,f'#pager .pg:nth-child({i+1}) .dis')
            if i==0:
                await E.evaluate("document.querySelector('#pager .pg .dis [data-vai=\"fx:vedi:.pg-andata\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))"); await E.wait_for_timeout(700)
                atteso(await E.evaluate("(()=>{const r=document.querySelector('#pager .pg .pg-andata').getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight+40})()"), 'Mezzi: «andata» porta al riquadro dell\'andata')
            if nome=='linee':
                await E.evaluate("document.querySelector('#pager .pg:nth-child(%d) .dis [data-vai=\"pg:0\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))"%(i+1)); await E.wait_for_timeout(1500); atteso(await E.evaluate("pgT")==0, 'Mezzi: «le tue» torna alla prima linea')
        # ---- una sezione con più ampliamenti: un tasto per ciascuno, con il suo riassunto ----
        await B.evaluate("apri('angolo')"); await B.wait_for_timeout(900); await B.evaluate(VIA); t=await controlla(B,'Il mio angolo',2)
        atteso([x['v'] for x in t]==['mod:angolo:barzellette','mod:angolo:settimana'], 'angolo: un tasto per ogni ampliamento: '+str([x['v'] for x in t]))
        await B.evaluate(TOCCA,'mod:angolo:settimana'); await B.wait_for_timeout(1200); atteso(await B.evaluate("FM.sezioneAperta()")=='settimana', 'angolo: il tasto apre l\'ampliamento')
        t=await controlla(B,'La mia settimana',3); await B.evaluate(TOCCA,'fx:click:#fmMod [data-a="nuova"]'); await B.wait_for_timeout(600); atteso(await B.locator('#sC').count()==1, 'Settimana: «nuova» apre la nuova attività')
        # ---- Regia: nelle sezioni con gli ampliamenti (Noi due, l'angolo) ci sono i tasti, non più il disegno dello zaino (che è nascosto) ----
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(900); await R.click('#fmTab [data-t=oggi]'); await R.wait_for_timeout(700)
        await R.click('#fmMenuBtn'); await R.wait_for_timeout(300); voci=await R.evaluate("[...document.querySelectorAll('#fmMenuV [data-k]')].map(b=>b.dataset.k)"); await R.evaluate("document.querySelector('#fmMenuBtn').click()"); print('Regia, voci del menu:', voci)
        visti=0
        for k in [x for x in ['noi','angolo'] if x in voci]:
            await R.click('#fmMenuBtn'); await R.wait_for_timeout(300); await R.click(f'#fmMenuV [data-k={k}]'); await R.wait_for_timeout(1000)
            dis=await R.evaluate("(()=>{const d=document.getElementById('fmDis');return {testo:d?d.textContent:'',tasti:[...document.querySelectorAll('#fmDis [data-vai]')].map(g=>g.dataset.vai)}})()"); print('Regia,',k+':',dis['tasti'])
            atteso('zaino' not in dis['testo'].lower() and len(dis['tasti'])>=2, 'Regia, «%s»: tasti al posto del disegno, e niente zaino: %s' % (k, dis['testo'][:60]))
            if k=='angolo': await R.screenshot(path=os.path.join(TMP,'tasti_regia_angolo.png'))
            if k=='angolo':
                visti+=1; atteso(dis['tasti']==['mod:angolo:barzellette','mod:angolo:settimana'], 'Regia, angolo: un tasto per ampliamento: %s' % dis['tasti'])
                await R.evaluate("document.querySelector('#fmDis [data-vai=\"mod:angolo:barzellette\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))"); await R.wait_for_timeout(1500)
                t2=await R.evaluate("[...document.querySelectorAll('#fmDis [data-vai]')].map(g=>g.dataset.vai)"); atteso(await R.evaluate("FM.sezioneAperta()")=='barzellette' and 'az:barzellette:indice' in t2, 'Regia: il tasto apre le barzellette, che portano i loro tasti: %s' % t2)
                await R.evaluate("document.querySelector('#fmDis [data-vai=\"az:barzellette:indice\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))"); await R.wait_for_timeout(700); atteso(await R.locator('.bz-indice').count()==1, 'Regia: il tasto «indice» apre l\'indice')
        atteso(visti==1, 'Regia: la sezione dell\'angolo ha i tasti (viste %d)' % visti)
        # ---- «Riduci movimento»: i tasti restano, fermi ----
        await E.evaluate("window.FM_DIS_FERMO=true; document.getElementById('fmDis').dataset.ora=''; apri('casa')"); await E.wait_for_timeout(700)
        atteso(len(await tasti(E))==4 and not await E.evaluate("!!document.querySelector('#fmDis animate, #fmDis animateTransform')"), 'con «Riduci movimento» i tasti ci sono ma non si muovono')
        await E.set_viewport_size({'width':320,'height':568}); await E.wait_for_timeout(500); t=await tasti(E); pr=await E.evaluate(CHK)
        atteso(not pr and all(x['w']>=44 and x['h']>=44 for x in t), f'a 320 punti i tasti restano grandi abbastanza: {[(x["w"],x["h"]) for x in t]} {pr}')
        print('errori',eR,eE,eB); await b.close()
asyncio.run(main())
