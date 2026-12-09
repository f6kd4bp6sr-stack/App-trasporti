import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio, datetime
"""«Percorso» (percorso.js) nelle app di a e d: niente più linea fissa (3 e 13 tolte), si scelgono partenza e arrivo, il percorso si calcola sul
telefono dai dati GTT (diretto o con i cambi), con i dettagli fermata per fermata; gli orari veri si chiedono a GTT (qui finta) solo a richiesta."""
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
ST="PERCORSO.stato()"
def ora(dm): return (datetime.datetime.now()+datetime.timedelta(minutes=dm)).strftime('%H:%M')
VERI=[True]
async def gtt_percorso(route):
    u=route.request.url
    if 'gtt.to.it' not in u: return await route.abort()
    if not VERI[0]: return await route.fulfill(json=[{'Linea':'99','Passaggi':ora(5)+';','PassaggiRT':[]}])   # la fermata risponde, ma senza la linea che serve
    return await route.fulfill(json=[{'Linea':l,'Passaggi':';'.join(ora(x) for x in range(a,120,p))+';','PassaggiRT':[ora(a)]} for l,a,p in (('13',6,9),('METRO',2,4),('35',3,10),('71',5,12),('56',4,11),('18',7,13))])
async def scegli(E, campo, testo):
    await E.evaluate("(k)=>document.querySelector('#pcBox [data-k=\"'+k+'\"]').click()", campo); await E.wait_for_timeout(250)
    await E.fill('#pcCerca', testo); await E.wait_for_timeout(350); n=await E.locator('#pcBox [data-pc="luogo"]').count()
    if n: await E.evaluate("document.querySelector('#pcBox [data-pc=\"luogo\"]').click()")
    await E.wait_for_timeout(900); return n
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'d'); await E._c.route(re.compile(r'https://(www\.gtt|gpa\.madbob).*'), gtt_percorso)
        notte=await E.evaluate("(()=>{const n=new Date(),m=n.getHours()*60+n.getMinutes();return m>=40&&m<290})()")
        await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(2200); await E.evaluate(VIA)
        tabs=await E.evaluate("[...document.querySelectorAll('.pgt button')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())"); t=await E.inner_text('#main')
        atteso('Percorso' in tabs[0] and not any('Linea' in x and x!='＋ Linea' for x in tabs) and await E.evaluate("JSON.stringify(linee())")=='[]' and 'Da dove a dove' in t, 'd: niente più linea 13; la prima pagina dei mezzi è «Percorso»: '+str(tabs))
        tt=await E.evaluate("[...document.querySelectorAll('#pager .dis [data-vai]')].filter(g=>g.getBoundingClientRect().width>0).map(g=>g.getAttribute('aria-label'))")
        atteso(len(tt)==4 and 'scegli la partenza' in tt[0] and "scegli l'arrivo" in tt[1], 'in cima i quattro tasti: da, a, orari, scambia: '+str(tt))
        # ---- scelta di partenza e arrivo ----
        await E.evaluate("document.querySelector('#pcBox [data-k=\"da\"]').click()"); await E.wait_for_timeout(250)
        atteso(await E.locator('#pcBox [data-pc="qui"]').count()==1 and await E.evaluate("document.activeElement&&document.activeElement.id")=='pcCerca', 'toccando «Partenza»: il campo per cercare e «Dove sono adesso»')
        await E.fill('#pcCerca','zzqq'); await E.wait_for_timeout(300); atteso('Nessuna fermata' in await E.inner_text('#pcBox'), 'un nome che non esiste: lo dice')
        await E.fill('#pcCerca','campan'); await E.wait_for_timeout(350); r=await E.evaluate("[...document.querySelectorAll('#pcBox [data-pc=\"luogo\"]')].map(b=>b.innerText.replace(/\\n/g,' | '))")
        atteso(len(r)>=1 and 'Campanella' in r[0] and '13' in r[0] and await E.evaluate("document.activeElement.id")=='pcCerca' and await E.input_value('#pcCerca')=='campan', 'cercando «campan» esce Campanella con le sue linee, e il cursore resta nel campo: '+str(r[:2]))
        await E.evaluate("document.querySelector('#pcBox [data-pc=\"luogo\"]').click()"); await E.wait_for_timeout(300)
        atteso(await E.evaluate("document.querySelector('#pcBox [data-k=\"a\"]').getAttribute('aria-expanded')")=='true', 'scelta la partenza, si passa da soli all\'arrivo')
        await E.fill('#pcCerca','gran madre'); await E.wait_for_timeout(350); await E.evaluate("document.querySelector('#pcBox [data-pc=\"luogo\"]').click()"); await E.wait_for_timeout(1000)
        s=await E.evaluate(ST); t=await E.inner_text('#pcBox'); print('stato', s)
        if notte: print('(di notte passano solo le notturne: i controlli sul percorso di giorno si saltano)')
        else:
            atteso(s['da']=='Campanella Cap' and s['a']=='Gran Madre' and s['n']>=1 and s['cambi']==0 and 20<=s['min']<=45, 'Campanella → Gran Madre: c\'è il diretto (il 13), in un tempo sensato: '+str(s))
            atteso('diretto' in t and 'Sali a' in t and 'Scendi a' in t and 'palina' in t and 'circa' in t and 'Orari stimati' in t and s['orari'] and not s['orari']['veri'], 'dettagli: dove si sale e dove si scende, con gli orari stimati finché non si chiedono quelli veri')
            atteso(await E.evaluate("[...document.querySelectorAll('#pcDett details')].length")>=1 and 'XVIII Dicembre' in await E.evaluate("(()=>{const d=document.querySelector('#pcDett details');d.open=true;return d.innerText})()"), '«Tutte le fermate» si apre: l\'elenco con gli orari (i numeri romani restano maiuscoli)')
            # ---- un percorso con il cambio ----
            await scegli(E,'a','lingotto'); s=await E.evaluate(ST); t=await E.inner_text('#pcBox')
            atteso(s['a']=='Lingotto' and s['n']>=2 and s['cambi']>=1 and 'Cambio' in t and t.count('Sali a')>=2 and 'Scegli il percorso' in t and 'il più veloce' in t, 'Campanella → Lingotto: più proposte, con il cambio di linea spiegato: '+str(s))
            m0=s['min']; await E.evaluate("document.querySelector('#pcBox [data-pc=\"opz\"][data-i=\"1\"]').click()"); await E.wait_for_timeout(500); s2=await E.evaluate(ST)
            atteso(s2['min']>=m0 and await E.evaluate("document.querySelector('#pcBox [data-pc=\"opz\"][data-i=\"1\"]').getAttribute('aria-pressed')")=='true', 'toccando la seconda proposta i dettagli diventano i suoi')
            await E.evaluate("document.querySelector('#pcBox [data-pc=\"opz\"][data-i=\"0\"]').click()"); await E.wait_for_timeout(400)
            # ---- orari veri, a richiesta ----
            await E.evaluate("document.querySelector('#pcBox [data-pc=\"orari\"]').click()"); await E.wait_for_timeout(2500); s=await E.evaluate(ST); t=await E.inner_text('#pcBox')
            atteso(s['orari'] and s['orari']['veri'] and '● reale' in t and 'Passaggi dopo' in t and 'Partenze lette adesso da GTT' in t and 'attesa' in t, '«Orari veri adesso»: partenze lette da GTT, attesa al cambio e passaggi successivi: '+str(s['orari']))
            tt=await E.evaluate("[...document.querySelectorAll('#pager .dis [data-vai]')].filter(g=>g.getBoundingClientRect().width>0).map(g=>g.getAttribute('aria-label'))"); atteso('Campanella' in tt[0] and 'Lingotto' in tt[1] and '→' in tt[2], 'i tasti in cima portano partenza, arrivo e orari: '+str(tt))
            VERI[0]=False; await E.evaluate("Object.keys(RTS).forEach(k=>delete RTS[k])"); await E.evaluate("document.querySelector('#pcBox [data-pc=\"orari\"]').click()"); await E.wait_for_timeout(2500); t=await E.inner_text('#pcBox')
            atteso('non dà passaggi' in t and not (await E.evaluate(ST))['orari']['veri'], 'se GTT non dà passaggi di quella linea lo si dice, e gli orari tornano stime'); VERI[0]=True
            for W in (390,320):
                await E.set_viewport_size({'width':W,'height':844 if W>380 else 568}); await E.wait_for_timeout(300); pr=await E.evaluate(CHK); atteso(not pr, f'impaginazione a {W} punti: {pr}')
            await E.set_viewport_size({'width':390,'height':844}); await E.screenshot(path=os.path.join(TMP,'percorso.png'),full_page=True)
            # ---- scambia; di notte solo le notturne ----
            await E.evaluate("document.querySelector('#pcBox [data-pc=\"gira\"]').click()"); await E.wait_for_timeout(900); s=await E.evaluate(ST); atteso(s['da']=='Lingotto' and s['a']=='Campanella Cap' and s['n']>=1, '«scambia»: il ritorno: '+str(s))
            await E.fill('#pcQuando','02:30'); await E.evaluate("document.querySelector('#pcQuando').dispatchEvent(new Event('change',{bubbles:true}))"); await E.wait_for_timeout(900); t=await E.inner_text('#pcBox')
            atteso('notturne' in t and not await E.evaluate("(()=>{const X=PERCORSO.prova,S=X.S;return (S.ris||[]).some(p=>p.passi.some(x=>x.vi!=null&&S.G.V[x.vi].quando!=='notte'))})()"), 'alle 2 e mezza di notte si usano solo le linee notturne, e lo si dice')
            await E.evaluate("document.querySelector('#pcBox [data-pc=\"ora\"]').click()"); await E.wait_for_timeout(900)
            atteso(not await E.evaluate("(()=>{const X=PERCORSO.prova,S=X.S;return (S.ris||[]).some(p=>p.passi.some(x=>x.vi!=null&&(S.G.V[x.vi].quando==='notte'||S.G.V[x.vi].quando==='speciale')))})()"), 'di giorno niente linee notturne, scolastiche o speciali')
        # ---- la scelta resta sul telefono; riaprendo c'è ancora ----
        await E.reload(); await E.wait_for_timeout(2500); await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(2500); s=await E.evaluate(ST)
        atteso(s['da'] and s['a'], 'riaprendo l\'app partenza e arrivo sono ancora lì: '+str(s))
        atteso('pc-da' not in json.dumps(await E.evaluate("FM.mio().prof||{}")), 'partenza e arrivo non finiscono nel profilo sincronizzato')
        # ---- una linea 13 già salvata nel profilo si toglie una volta sola; se uno la rimette, resta ----
        await E.evaluate("FM.profilo({linee:[{lin:'13',pal:['','']},{lin:'15',pal:['','']}]})"); await E.evaluate("window.dispatchEvent(new Event('fm-sync'))"); await E.wait_for_timeout(500)
        atteso(await E.evaluate("linee().map(l=>l.lin).join()")=='15', 'la 13 già salvata viene tolta, le altre linee restano')
        await E.evaluate("FM.profilo({linee:[{lin:'15',pal:['','']},{lin:'13',pal:['','']}]})"); await E.evaluate("window.dispatchEvent(new Event('fm-sync'))"); await E.wait_for_timeout(500)
        atteso(await E.evaluate("linee().map(l=>l.lin).join()")=='15,13', 'se poi la si rimette a mano, resta')
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(400); await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(1800)
        tabs=await E.evaluate("[...document.querySelectorAll('.pgt button')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())"); atteso('Linea 15' in tabs[0] and 'Percorso' in tabs[2] and 'Metro' in tabs[3], 'con delle linee, «Percorso» sta dopo le linee e prima della metro: '+str(tabs))
        await E.evaluate("document.querySelector('.pgt button[data-p=\"3\"]').click()"); await E.wait_for_timeout(900); atteso(await E.evaluate("document.querySelector('#pager .dis[data-dis=\"metro\"]').children.length")>0, 'la metro e le altre pagine restano al loro posto')
        # ---- a: lo stesso, senza la linea 3; b: niente pagina Percorso ----
        A,eA=await entra(b,R,'a'); await A.evaluate("apri('trasporti')"); await A.wait_for_timeout(2000)
        tabs=await A.evaluate("[...document.querySelectorAll('.pgt button')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())"); atteso('Percorso' in tabs[0] and not any(x.endswith('Linea 3') for x in tabs), 'a: niente più linea 3; c\'è «Percorso»: '+str(tabs))
        B,eB=await entra(b,R,'b'); await B.evaluate("apri('trasporti')"); await B.wait_for_timeout(1500)
        tabs=await B.evaluate("[...document.querySelectorAll('.pgt button')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())"); atteso(not any('Percorso' in x for x in tabs) and 'Linea 4' in tabs[0], 'b: resta com\'era, con la sua linea e senza «Percorso»: '+str(tabs))
        print('errori',eR,eE,eA,eB); await b.close()
asyncio.run(main())
