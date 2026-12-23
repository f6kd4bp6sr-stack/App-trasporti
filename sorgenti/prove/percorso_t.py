import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio, datetime
"""«Percorso» (percorso.js) nelle app di a e d: nessuna linea già pronta, si scelgono partenza e arrivo, il percorso si calcola sul
telefono dai dati GTT (diretto o con i cambi), con i dettagli fermata per fermata; gli orari veri si chiedono a GTT (qui finta) solo a richiesta."""
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
ST="PERCORSO.stato()"
def ora(dm): return (datetime.datetime.now()+datetime.timedelta(minutes=dm)).strftime('%H:%M')
VERI=[True]
async def gtt_percorso(route):
    u=route.request.url
    if 'gtt.to.it' not in u: return await route.abort()
    if not VERI[0]: return await route.fulfill(json=[{'Linea':'99','Passaggi':ora(5)+';','PassaggiRT':[]}])   # la fermata risponde, ma senza la linea che serve
    # la metro ha una palina sola per i due sensi: verso Bengasi ai minuti pari, verso Fermi ai dispari (così si vede se si prende il senso giusto)
    pari=[x for x in range(2,150) if (datetime.datetime.now()+datetime.timedelta(minutes=x)).minute%2==0][::2]; dispari=[x for x in range(2,150) if (datetime.datetime.now()+datetime.timedelta(minutes=x)).minute%2==1][::2]
    return await route.fulfill(json=[{'Linea':l,'Passaggi':';'.join(ora(x) for x in range(a,120,p))+';','PassaggiRT':[ora(a)]} for l,a,p in (('13',6,9),('35',3,10),('71',5,12),('56',4,11),('18',7,13))]+
        [{'Linea':'METRO','Direzione':'BENGASI','Passaggi':';'.join(ora(x) for x in pari)+';','PassaggiRT':[]},{'Linea':'METRO','Direzione':'FERMI','Passaggi':';'.join(ora(x) for x in dispari)+';','PassaggiRT':[]}])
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
        # (12/12/2026) linguette su una riga: le linee, Cerca, Percorso, Metro, ⋯. Chi non ha linee apre i mezzi direttamente su «Percorso»
        aperta=await E.evaluate("(document.querySelector('.pgt button[aria-selected=true]')||{innerText:''}).innerText.replace(/\\s+/g,' ').trim()")
        atteso('Percorso' in aperta and [x.split()[-1] for x in tabs]==['Cerca','Percorso','Metro','Altro'] and await E.evaluate("document.querySelectorAll('.pgt [data-g=l]').length")==0 and await E.evaluate("JSON.stringify(linee())")=='[]' and 'Da dove a dove' in t, 'd: niente più linea 13; i mezzi si aprono su «Percorso»: '+str(tabs)+' aperta: '+aperta)
        # i tasti disegnati in cima non ci sono più (ripetevano i comandi): partenza e arrivo sono i due campi della pagina, nella prima schermata
        tt=await E.evaluate("[...document.querySelectorAll('#pcBox [data-pc=\"campo\"]')].map(g=>{const r=g.getBoundingClientRect();return [g.dataset.k,g.innerText.replace(/\\s+/g,' ').trim(),r.width>0&&r.top>0&&r.bottom<innerHeight,Math.round(r.height)]})")
        atteso(await E.evaluate("document.querySelectorAll('#pager .dis').length")==0 and [x[0] for x in tt]==['da','a'] and all(x[2] and x[3]>=44 for x in tt), 'niente disegno in cima: i campi «da» e «a» sono subito in vista, alti almeno 44 punti: '+str(tt))
        # ---- scelta di partenza e arrivo ----
        await E.evaluate("document.querySelector('#pcBox [data-k=\"da\"]').click()"); await E.wait_for_timeout(250)
        atteso(await E.locator('#pcBox [data-pc="qui"]').count()==1 and await E.evaluate("document.activeElement&&document.activeElement.id")=='pcCerca', 'toccando «Partenza»: il campo per cercare e «Dove sono adesso»')
        await E.fill('#pcCerca','zzqq'); await E.wait_for_timeout(300); atteso('Nessuna fermata' in await E.inner_text('#pcBox'), 'un nome che non esiste: lo dice')
        await E.evaluate("window._campo=document.querySelector('#pcCerca')"); await E.fill('#pcCerca','campan'); await E.wait_for_timeout(350)
        atteso(await E.evaluate("document.querySelector('#pcCerca')===window._campo"), 'mentre si scrive il campo resta lo stesso (su iPhone ricrearlo chiuderebbe la tastiera): si rifà solo l\'elenco')
        r=await E.evaluate("[...document.querySelectorAll('#pcBox [data-pc=\"luogo\"]')].map(b=>b.innerText.replace(/\\n/g,' | '))")
        atteso(len(r)>=1 and 'Campanella' in r[0] and '13' in r[0] and await E.evaluate("document.activeElement.id")=='pcCerca' and await E.input_value('#pcCerca')=='campan', 'cercando «campan» esce Campanella con le sue linee, e il cursore resta nel campo: '+str(r[:2]))
        await E.evaluate("document.querySelector('#pcBox [data-pc=\"luogo\"]').click()"); await E.wait_for_timeout(300)
        atteso(await E.evaluate("document.querySelector('#pcBox [data-k=\"a\"]').getAttribute('aria-expanded')")=='true', 'scelta la partenza, si passa da soli all\'arrivo')
        await E.fill('#pcCerca','gran madre'); await E.wait_for_timeout(350); await E.evaluate("document.querySelector('#pcBox [data-pc=\"luogo\"]').click()"); await E.wait_for_timeout(1000)
        s=await E.evaluate(ST); t=await E.inner_text('#pcBox'); print('stato', s)
        if notte: print('(di notte passano solo le notturne: i controlli sul percorso di giorno si saltano)')
        else:
            atteso('tram' in await E.evaluate("FM.suoni.registro()"), 'scelto il percorso, suona il primo mezzo (qui il tram)')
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
            atteso(s['orari'] and s['orari']['veri'] and '● reale' in t and 'Parti dopo' in t and 'Passaggi dopo' in t and 'Partenze lette da GTT alle' in t and '(orario GTT)' in t, '«Orari veri adesso»: partenze lette da GTT, attesa al cambio e passaggi successivi: '+str(s['orari'])+str([k in t for k in ('● reale','Parti dopo','Passaggi dopo','Partenze lette da GTT alle','attesa','(orario GTT)')]))
            mm=await E.evaluate("(()=>{const o=PERCORSO.prova.S.orari, r=o.righe.find(x=>x.v&&x.v.tipo==='metro'); return r?[Math.round(r.dep)%2, r.v.verso, r.stimato]:null})()")
            atteso(mm and mm[0]==0 and 'BENGASI' in mm[1] and not mm[2], 'la metro: si prende il treno del senso giusto (verso Bengasi), non il primo che passa in stazione: '+str(mm))
            p0=s['orari']['parto']; n=await E.locator('#pcDett .pc-dopo button').count(); await E.evaluate("document.querySelector('#pcDett .pc-dopo button').click()"); await E.wait_for_timeout(2500); s3=await E.evaluate(ST)
            atteso(n>=1 and (s3['orari']['parto']>p0 or (p0>='20:00' and s3['orari']['parto']<'04:00')) and s3['orari']['veri'] and await E.input_value('#pcQuando')!='', f"«Parti dopo»: toccando un passaggio più tardi il percorso riparte da lì ({p0} → {s3['orari']['parto']})")
            await E.evaluate("document.querySelector('#pcBox [data-pc=\"ora\"]').click()"); await E.wait_for_timeout(900)
            tt=await E.evaluate("[...document.querySelectorAll('#pcBox [data-pc=\"campo\"]')].map(g=>g.innerText.replace(/\\s+/g,' ').trim())"); so=await E.evaluate("PERCORSO.stato().orari"); atteso('Campanella' in tt[0] and 'Lingotto' in tt[1] and so and so['parto'] and so['arrivo'], 'la pagina porta partenza, arrivo e orari (senza più i tasti disegnati in cima): '+str(tt)+' '+str(so))
            VERI[0]=False; await E.evaluate("Object.keys(RTS).forEach(k=>delete RTS[k]); FM.orari.dimentica()"); await E.evaluate("document.querySelector('#pcBox [data-pc=\"orari\"]').click()"); await E.wait_for_timeout(2500); t=await E.inner_text('#pcBox')
            atteso('non dà passaggi della linea 13' in t and not (await E.evaluate(ST))['orari']['veri'], 'se GTT non dà passaggi di quella linea lo si dice sotto quel mezzo, e gli orari tornano stime'); VERI[0]=True
            # ---- avvisi GTT: lo sciopero si vede sempre, l'avviso di una linea solo se il percorso la usa ----
            await E.evaluate("window._att=FM_AVVISI.attivi; FM_AVVISI.attivi=()=>[{linee:['*'],titolo:'Sciopero di 24 ore <b>x</b>',quando:'sciopero',da:Date.now(),a:null,url:''},{linee:['13'],titolo:'Linea 13 deviata in via Cibrario',quando:'',da:Date.now(),a:null,url:''},{linee:['99'],titolo:'Linea 99 sospesa',quando:'',da:Date.now(),a:null,url:''}]")
            await E.evaluate("document.querySelector('#pcBox [data-pc=\"opz\"][data-i=\"0\"]').click()"); await E.wait_for_timeout(500); t=await E.inner_text('#pcBox')
            atteso(t.count('Sciopero di 24 ore <b>x</b>')>=1 and 'Linea 13 deviata' in t and 'Linea 99' not in t and not await E.evaluate("!!document.querySelector('#pcBox .avv b b')"), 'avvisi GTT: lo sciopero in cima, l\'avviso della linea 13 nel percorso che la usa, niente per le linee che non c\'entrano')
            await E.evaluate("FM_AVVISI.attivi=window._att;0")
            # ---- a piedi se è vicino; feste; metro chiusa ----
            await scegli(E,'da','statuto'); await scegli(E,'a','xviii dicembre'); s=await E.evaluate(ST); t=await E.inner_text('#pcOpz')
            atteso('a piedi' in t and 'senza mezzi' in t and s['n']>=2 and not s['piedi'], 'tra due fermate vicine c\'è anche «a piedi», ma si apre sul percorso con i mezzi: '+str(s))
            await E.evaluate("[...document.querySelectorAll('#pcBox [data-pc=\"opz\"]')].find(b=>/a piedi/.test(b.innerText)).click()"); await E.wait_for_timeout(400); t=await E.inner_text('#pcDett')
            atteso('A piedi' in t and 'minuti' in t and await E.locator('#pcDett [data-pc="orari"]').count()==0, 'il dettaglio «a piedi»: minuti e distanza, senza il tasto degli orari')
            await scegli(E,'da','campanella'); await scegli(E,'a','lingotto')
            fq=await E.evaluate("(()=>{const m={};PERCORSO.prova.S.G.V.forEach(v=>{m[v.lin]=v.quando});return m})()")
            atteso(all(fq.get(l)=='' for l in ('10','20','38','45','50','54','67')) and all(fq.get(l)=='feriale' for l in ('51','58','66','SE2')) and fq.get('5/')=='lunven', f"le linee col capolinea diverso nei festivi (10, 20…) passano anche la domenica; quelle solo feriali no: { {l:fq.get(l) for l in ('10','20','38','45','50','54','67','51','58','66','SE2','5/')} }")
            await E.evaluate("PERCORSO.prova.S.opz._f=PERCORSO.prova.S.opz.festivo; PERCORSO.prova.S.opz.festivo=()=>true;0"); await E.fill('#pcQuando','10:30'); await E.evaluate("document.querySelector('#pcQuando').dispatchEvent(new Event('change',{bubbles:true}))"); await E.wait_for_timeout(900)
            fe=await E.evaluate("(()=>{const X=PERCORSO.prova,S=X.S,g=X.giornoDi(630+1440);return [g.gs,(S.ris||[]).some(p=>p.passi.some(x=>x.vi!=null&&S.G.V[x.vi].quando==='feriale'))]})()")
            atteso(fe[0]==0 and not fe[1] and ('Giorno di festa' in await E.inner_text('#pcBox') or await E.evaluate("new Date().getDay()") in (6,0)), 'in un giorno di festa valgono le linee della domenica (niente «feriali»), e lo si dice: '+str(fe))
            await E.evaluate("PERCORSO.prova.S.opz.festivo=PERCORSO.prova.S.opz._f; PERCORSO.prova.S.opz._m=PERCORSO.prova.S.opz.orarioMetro; PERCORSO.prova.S.opz.orarioMetro=()=>({apre:330,ultima:480});0"); await E.fill('#pcQuando','12:00'); await E.evaluate("document.querySelector('#pcQuando').dispatchEvent(new Event('change',{bubbles:true}))"); await E.wait_for_timeout(900)
            mc=await E.evaluate("(()=>{const S=PERCORSO.prova.S;return [(S.ris||[]).length,(S.ris||[]).some(p=>p.passi.some(x=>x.vi!=null&&S.G.V[x.vi].tipo==='metro'))]})()")
            atteso(mc[0]>=1 and not mc[1] and 'la metro è chiusa' in await E.inner_text('#pcBox'), 'quando la metro è chiusa non la si propone, e lo si dice: '+str(mc))
            await E.evaluate("PERCORSO.prova.S.opz.orarioMetro=PERCORSO.prova.S.opz._m;0"); await E.evaluate("document.querySelector('#pcBox [data-pc=\"ora\"]').click()"); await E.wait_for_timeout(900)
            pic=await E.evaluate("[...document.querySelectorAll('#pcBox button')].filter(b=>b.getBoundingClientRect().width>0&&b.getBoundingClientRect().height<43.5).map(b=>b.innerText.trim().slice(0,20)+' '+Math.round(b.getBoundingClientRect().height))"); atteso(not pic, 'tutti i tasti di «Percorso» sono alti almeno 44 punti: '+str(pic))
            await E.evaluate("document.documentElement.dataset.tema='scuro'"); await E.wait_for_timeout(300); pr=await E.evaluate(CHK); atteso(not pr, f'impaginazione con il tema scuro: {pr}'); await E.screenshot(path=os.path.join(TMP,'percorso_scuro.png'),full_page=True); await E.evaluate("delete document.documentElement.dataset.tema")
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
        # ---- linee scelte a mano (20/12/2026: nessuna linea già pronta né tolta dalla costruzione): restano come le ha messe ----
        await E.evaluate("FM.profilo({linee:[{lin:'15',pal:['','']},{lin:'13',pal:['','']}]})"); await E.evaluate("window.dispatchEvent(new Event('fm-sync'))"); await E.wait_for_timeout(500)
        atteso(await E.evaluate("linee().map(l=>l.lin).join()")=='15,13', 'le linee messe a mano restano tutte, nell\'ordine scelto')
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(400); await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(1800)
        tabs=await E.evaluate("[...document.querySelectorAll('.pgt button')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())"); atteso([x.split()[-1] for x in tabs]==['15','13','Cerca','Percorso','Metro','Altro'], 'con delle linee: i gettoni delle linee, poi Cerca, «Percorso» e la metro: '+str(tabs))
        await E.evaluate("document.querySelector('.pgt button[data-p=\"4\"]').click()"); await E.wait_for_timeout(900); atteso(await E.evaluate("pgT")==4 and await E.evaluate("(()=>{const r=document.querySelector('#metroBox').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1&&document.querySelector('#metroBox').children.length>0})()"), 'la metro e le altre pagine restano al loro posto')
        # ---- a: lo stesso, senza la linea 3; b: niente pagina Percorso ----
        A,eA=await entra(b,R,'a'); await A.evaluate("apri('trasporti')"); await A.wait_for_timeout(2000)
        tabs=await A.evaluate("[...document.querySelectorAll('.pgt button')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())"); atteso(any('Percorso' in x for x in tabs) and not any(x.split()[-1]=='3' for x in tabs), 'a: niente più linea 3; c\'è «Percorso»: '+str(tabs))
        B,eB=await entra(b,R,'b',linee=['4']); await B.evaluate("apri('trasporti')"); await B.wait_for_timeout(1500)
        tabs=await B.evaluate("[...document.querySelectorAll('.pgt button')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())"); atteso(not any('Percorso' in x for x in tabs) and tabs[0].split()[-1]=='4', 'b: resta com\'era, con la sua linea e senza «Percorso»: '+str(tabs))
        # ---- anche in Muoviti (10/12/2026): la pagina «Percorso»; dal 12/12/2026 è la quinta linguetta di una riga sola (10, 60+10, 3, Cerca, Percorso, Metro, ⋯) ----
        await R._c.route(re.compile(r'https://(www\.gtt|gpa\.madbob).*'), gtt_percorso); VERI[0]=True
        await R.evaluate("document.querySelector('#fmTab [data-t=muoviti]').click()"); await R.wait_for_timeout(800)
        tb=await R.evaluate("[...document.querySelectorAll('.pgt button')].map(b=>[b.dataset.p,b.innerText.replace(/\\s+/g,' ').trim(),Math.round(b.getBoundingClientRect().top),Math.round(b.getBoundingClientRect().width)])")
        atteso(len(tb)==7 and tb[4][0]=='4' and tb[4][1].split()[-1]=='Percorso' and len({x[2] for x in tb})==1 and [x[1].split()[-1] for x in tb]==['10','60+10','3','Cerca','Percorso','Metro','Altro'], 'Muoviti: sette pagine su una riga; «Percorso» è la quinta linguetta, dopo i mezzi e Cerca: '+str(tb))
        await R.click('.pgt [data-p="4"]'); await R.wait_for_timeout(2500)
        atteso('Da dove a dove' in await R.inner_text('#pcBox') and await R.evaluate("document.querySelector('#pcBox').classList.contains('fm')") and await R.evaluate("localStorage.getItem('mv-pagina')")=='4', 'Muoviti: toccandolo si apre «Da dove a dove»')
        await R.evaluate("document.querySelector('#pcBox [data-k=\"da\"]').click()"); await R.wait_for_timeout(300); await R.fill('#pcCerca','campan'); await R.wait_for_timeout(400); await R.evaluate("document.querySelector('#pcRis [data-pc=\"luogo\"]').click()"); await R.wait_for_timeout(500)
        await R.fill('#pcCerca','corso vittorio emanuele 40'); await R.wait_for_timeout(400); atteso(await R.locator('#pcRis .pc-via').count()==1, 'Muoviti: anche qui si cerca per vie e corsi'); await R.evaluate("document.querySelector('#pcRis button.vicino').click()"); await R.wait_for_timeout(1800)
        sR=await R.evaluate("PERCORSO.stato()"); atteso(sR['da'].startswith('Campanella') and sR['a'] and sR.get('min') and await R.locator('#pcOpz [data-pc="opz"]').count()>=1 and not await R.evaluate(CHK), 'Muoviti: da Campanella a corso Vittorio il percorso si calcola, pagina a posto: '+str(sR)[:150]+' '+str(await R.evaluate(CHK)))
        await R.evaluate("PERCORSO.orariVeri()"); await R.wait_for_timeout(1500); sR=await R.evaluate("PERCORSO.stato()"); atteso(sR['orari'] and sR['orari'].get('veri') in (True,False) and not sR['chiedo'], 'Muoviti: «Orari veri adesso» chiede a GTT (qui finta) e risponde: '+str(sR['orari']))
        # «Nuovo percorso»: partenza e arrivo restano in memoria (anche chiudendo l'app) finché non si tocca questo tasto
        cb=await R.evaluate("[...document.querySelectorAll('#pcBox .pc-campo .cb')].map(x=>x.innerText)"); qv=await R.input_value('#pcQuando')
        atteso(cb==['cambia','cambia'] and re.match(r'^\d\d:\d\d$',qv) and await R.get_attribute('#pcBox [data-pc="ora"]','aria-pressed')=='true', 'su ogni campo c\'è scritto «cambia», e l\'ora di partenza mostra adesso invece di un riquadro vuoto: '+str(cb)+' '+qv)
        await R.reload(); await R.wait_for_timeout(1500); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"); await R.evaluate("document.querySelector('#fmTab [data-t=muoviti]').click()"); await R.wait_for_timeout(2500)
        sR2=await R.evaluate("PERCORSO.stato()"); atteso(sR2['da']==sR['da'] and sR2['a']==sR['a'] and await R.locator('#pcBox [data-pc="nuovo"]').count()==1, 'riaprendo l\'app il percorso è ancora quello, e c\'è il tasto «Nuovo percorso»: '+str(sR2)[:90])
        await R.click('#pcBox [data-pc="nuovo"]'); await R.wait_for_timeout(500); sR3=await R.evaluate("PERCORSO.stato()")
        atteso(not sR3['da'] and not sR3['a'] and await R.evaluate("document.activeElement&&document.activeElement.id")=='pcCerca' and await R.evaluate("(localStorage.getItem('mv-pc-da')||'').replace(/\"/g,'')+(localStorage.getItem('mv-pc-a')||'').replace(/\"/g,'')")=='' and await R.locator('#pcOpz [data-pc="opz"]').count()==0 and await R.locator('#pcBox [data-pc="nuovo"]').count()==0, '«Nuovo percorso» svuota partenza e arrivo (anche in memoria) e apre subito la ricerca della partenza: '+str(sR3)[:80])
        await R.fill('#pcCerca','campan'); await R.wait_for_timeout(400); await R.evaluate("document.querySelector('#pcRis [data-pc=\"luogo\"]').click()"); await R.wait_for_timeout(500); await R.fill('#pcCerca','castello'); await R.wait_for_timeout(400); await R.evaluate("document.querySelector('#pcRis [data-pc=\"luogo\"]').click()"); await R.wait_for_timeout(1800)
        sR4=await R.evaluate("PERCORSO.stato()"); atteso(sR4['da'].startswith('Campanella') and sR4['a'].startswith('Castello') and sR4.get('min'), 'e si sceglie un percorso nuovo: '+str(sR4)[:90])
        await R.set_viewport_size({'width':375,'height':667}); await R.wait_for_timeout(300); atteso(not await R.evaluate(CHK), 'Muoviti a 375: la pagina del percorso sta nello schermo: '+str(await R.evaluate(CHK)))
        print('errori',eR,eE,eA,eB); await b.close()
asyncio.run(main())
