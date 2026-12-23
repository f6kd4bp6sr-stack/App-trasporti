import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # la prova usa la chat: Regia dà il modulo «Messaggi»
import asyncio
"""Tasti funzione animati in cima alla pagina (FM_DISEGNI.tasti): sono abbastanza grandi, portano i dati veri e ognuno fa quello che dice.
(12/12/2026, «Trasporti e Oggi più semplici») Nelle app personali la striscia resta solo negli ampliamenti con tasti propri (Calcio, Carte,
Barzellette: provati anche in calcio_t, carte_t e barzellette_t). Oggi, Calendario, Messaggi, Turni, La mia settimana, l'elenco di una sezione e
le pagine dei mezzi non ce l'hanno più, perché ripeteva linguette e comandi: qui si verifica che non ci sia e che ogni cosa che faceva
si faccia ancora dalla pagina, con un bersaglio grande abbastanza. In Regia (dentro Muoviti) le sezioni hanno ancora i loro tasti."""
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
SENZA="document.querySelectorAll('#fmDis [data-vai], #pager .dis [data-vai]').length"
ALTO="(sel)=>[...document.querySelectorAll(sel)].filter(x=>x.getBoundingClientRect().width>0).map(x=>Math.round(x.getBoundingClientRect().height))"
async def senza(E, dove, sel):
    """La striscia non c'è; i comandi della pagina (sel) ci sono, visibili e alti almeno 40 punti; impaginazione a posto."""
    n=await E.evaluate(SENZA); h=await E.evaluate(ALTO, sel); pr=await E.evaluate(CHK); print(dove+':', 'tasti disegnati', n, '| comandi della pagina', h)
    atteso(n==0, f'{dove}: niente striscia di tasti disegnati in cima (trovati {n})')
    atteso(len(h)>0 and all(x>=40 for x in h), f'{dove}: i comandi stanno nella pagina, alti almeno 40 punti: {h}')
    atteso(not pr, f'{dove}: impaginazione: {pr}')
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'e',linee=['10','60']); B,eB=await entra(b,R,'b',linee=['4'])
        # un messaggio di un altro: sul tasto «messaggi» di Oggi compare il numero dei nuovi
        await B.evaluate("FM.invia('Ciao a tutti <b>!')"); await B.evaluate("FM.sync()"); await B.wait_for_timeout(900); await E.evaluate("FM.sync()"); await E.wait_for_timeout(900)
        # ---- Oggi: niente striscia; fermate vicine, messaggi (con il numero dei nuovi) e calendario sono riquadri della pagina, una volta sola ----
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(900); await E.evaluate(VIA)
        await senza(E,'Oggi','#main [data-go=messaggi], #main [data-go=calendario], #main .vc-oggi')
        atteso(await E.locator('#main [data-go=messaggi]').count()==1 and '1' in await E.inner_text('#main [data-go=messaggi]') and 'da leggere' in await E.inner_text('#main [data-go=messaggi]'), 'Oggi: il riquadro dei messaggi porta il numero dei nuovi: '+(await E.inner_text('#main [data-go=messaggi]')).replace('\n',' '))
        atteso(await E.locator('#main .vc-oggi').count()==1 and (await E.inner_text('#main')).count('Fermate vicine')==1 and await E.locator('#main [data-go=calendario]').count()==1, 'Oggi: «Fermate vicine» e il calendario compaiono una volta sola')
        await E.evaluate("document.querySelector('#main [data-go=calendario]').click()"); await E.wait_for_timeout(700); atteso(await E.evaluate("pagina")=='calendario', 'Oggi: il riquadro del calendario porta al calendario')
        # ---- Calendario: le linguette della pagina fanno quello che facevano i tasti ----
        await senza(E,'Calendario','.cal-tab [data-pag]')
        await E.evaluate("document.querySelector('.cal-tab [data-pag=\"1\"]').click()"); await E.wait_for_timeout(500); atteso(await E.locator('#fmEn').count()==1 and await E.locator('.cal-tab .on').inner_text()!='', 'Calendario: «＋ Nuovo» apre il modulo del nuovo appuntamento')
        await E.fill('#fmEn','Pizza <i>x</i>'); await E.evaluate("(()=>{const d=new Date(Date.now()+20*60000),p=n=>String(n).padStart(2,'0');document.getElementById('fmCq').value=d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+'T'+p(d.getHours())+':'+p(d.getMinutes());window._ora=p(d.getHours())+':'+p(d.getMinutes())})()"); ORA=await E.evaluate('_ora') # fra venti minuti: prima di qualunque altra cena della famiglia finta, in qualunque giorno si provi
        await E.click('[data-a=nuovo]'); await E.wait_for_timeout(900); t=await E.inner_text('#main'); print('dopo il nuovo appuntamento:', t.replace('\n',' | ')[:160])
        atteso(ORA in t and 'Pizza <i>x</i>' in t and not await E.evaluate("!!document.querySelector('#main .ev i, #main .ev-t i')"), 'Calendario: il nuovo appuntamento è nella pagina (titolo come testo)')
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(700); t=await E.inner_text('#main [data-go=calendario]'); atteso('Pizza <i>x</i>' in t and ORA in t and await E.locator('#main [data-go=calendario]').count()==1, 'Oggi: un solo riquadro con l\'appuntamento più vicino: '+t.replace('\n',' '))
        # ---- Messaggi: scrivi, proponi e sondaggio sono i comandi della pagina ----
        await E.evaluate("apri('messaggi')"); await E.wait_for_timeout(900); await senza(E,'Messaggi','#fmTxt, [data-a="formProp"], [data-a="formSond"]')
        await E.evaluate("document.querySelector('[data-a=\"formProp\"]').click()"); await E.wait_for_timeout(600); atteso(await E.locator('.prform #fmPq').count()==1, 'Messaggi: «proponi» apre il modulo della proposta')
        await E.evaluate("document.querySelector('[data-a=formChiudi]').click()"); await E.wait_for_timeout(300)
        await E.evaluate("document.querySelector('[data-a=\"formSond\"]').click()"); await E.wait_for_timeout(600); atteso(await E.locator('.prform #fmSq').count()==1, 'Messaggi: «sondaggio» apre il modulo della domanda')
        await E.evaluate("document.querySelector('[data-a=formChiudi]').click()"); await E.wait_for_timeout(300)
        # ---- Turni: le schede della pagina (Oggi, Mese, Contratto) ----
        await E.evaluate("document.activeElement&&document.activeElement.blur()"); await E.evaluate("apriAmpliamento('mio','turni')"); await E.wait_for_timeout(1500); await E.evaluate(VIA); await senza(E,'Turni','.tu-tabs [data-pag]')
        await E.evaluate("document.querySelector('.tu-tabs [data-pag=\"2\"]').click()"); await E.wait_for_timeout(700); atteso('Contratto' in await E.locator('.tu-tabs .on').inner_text(), 'Turni: la scheda «Contratto» apre la pagina del contratto')
        await E.evaluate("document.querySelector('.tu-tabs [data-pag=\"1\"]').click()"); await E.wait_for_timeout(700); atteso('Mese' in await E.locator('.tu-tabs .on').inner_text(), 'Turni: la scheda «Mese» apre le ore del mese')
        # ---- i mezzi: niente disegni in cima alle pagine; una riga di linguette e, nelle linee, la riga di stato al posto del tasto ----
        await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(1200); await E.evaluate(VIA); n=await E.evaluate("linee().length"); np=await E.locator('#pager .pg').count()
        for i in range(np):
            await E.evaluate(f"(()=>{{const P=document.getElementById('pager');P.scrollTo({{left:{i}*P.clientWidth}})}})()"); await E.wait_for_timeout(1100)
            await senza(E,f'Mezzi · pagina {i+1}','.pgt button')
            atteso(await E.evaluate("pgT")==i and await E.evaluate("document.querySelectorAll('#pager .dis').length")==0, f'Mezzi: scorrendo si arriva alla pagina {i+1}, senza disegni in cima')
            if i<n:
                h=await E.evaluate(ALTO, f'#pager .pg:nth-child({i+1}) [data-gtt]'); atteso(h and h[0]>=40 and await E.evaluate(f"document.querySelectorAll('#pager .pg:nth-child({i+1}) .pg-andata, #pager .pg:nth-child({i+1}) .pg-ritorno').length")==2, f'Mezzi: la linea ha la riga di stato (alta {h}) e i riquadri di andata e ritorno')
        await E.evaluate("document.querySelector('.pgt button[data-p=\"0\"]').click()"); await E.wait_for_timeout(1200); atteso(await E.evaluate("pgT")==0, 'Mezzi: la linguetta della propria linea torna alla prima linea')
        # ---- una sezione con più ampliamenti: le schede della pagina aprono ciascuno; «La mia settimana» ha il suo tasto «nuova» ----
        await B.evaluate("apri('angolo')"); await B.wait_for_timeout(900); await B.evaluate(VIA); await senza(B,'Il mio angolo','#main [data-sezmod]')
        atteso(await B.evaluate("[...document.querySelectorAll('#main [data-sezmod]')].map(x=>x.dataset.sezmod)")==['barzellette','settimana'], 'angolo: una scheda per ogni ampliamento')
        await B.evaluate("document.querySelector('#main [data-sezmod=settimana]').click()"); await B.wait_for_timeout(1200); atteso(await B.evaluate("FM.sezioneAperta()")=='settimana', 'angolo: la scheda apre l\'ampliamento')
        await senza(B,'La mia settimana','#fmMod [data-a="nuova"]'); await B.evaluate("document.querySelector('#fmMod [data-a=\"nuova\"]').click()"); await B.wait_for_timeout(600); atteso(await B.locator('#sC').count()==1, 'Settimana: «nuova» apre la nuova attività')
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
        # ---- dove la striscia resta (un ampliamento con tasti propri: le barzellette di b): grande, animata, e ferma con «Riduci movimento» ----
        await B.evaluate("apriAmpliamento('angolo','barzellette')"); await B.wait_for_timeout(1500); await B.evaluate(VIA); t=await controlla(B,'Barzellette',len(await tasti(B)))
        atteso(len(t)>=3 and await B.evaluate("!!document.querySelector('#fmDis animate, #fmDis animateTransform')") and not await B.evaluate("!!document.querySelector('#fmDis b, #fmDis script')"), 'negli ampliamenti con tasti propri la striscia c\'è ancora, animata, e i testi dei dati restano testo')
        await B.evaluate("window.FM_DIS_FERMO=true; document.getElementById('fmDis').dataset.ora=''; render()"); await B.wait_for_timeout(700)
        atteso(len(await tasti(B))==len(t) and not await B.evaluate("!!document.querySelector('#fmDis animate, #fmDis animateTransform')"), 'con «Riduci movimento» i tasti ci sono ma non si muovono')
        await B.set_viewport_size({'width':320,'height':568}); await B.wait_for_timeout(500); t=await tasti(B); pr=await B.evaluate(CHK)
        atteso(not pr and all(x['w']>=44 and x['h']>=44 for x in t), f'a 320 punti i tasti restano grandi abbastanza: {[(x["w"],x["h"]) for x in t]} {pr}')
        print('errori',eR,eE,eB); await b.close()
asyncio.run(main())
