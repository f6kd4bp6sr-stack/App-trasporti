import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio, datetime
"""Ampliamento Calcio: scelta della squadra del cuore (per tutti, tra le venti), un'altra da seguire, il campo dietro la pagina, pagine delle squadre e della Serie A, aggiornamento a richiesta,
trascinando verso il basso e da solo all'apertura dell'app. Il servizio dei risultati è finto (dati inventati)."""
NOMI=[('103','AC Milan','MIL'),('110','Internazionale','INT'),('111','Juventus','JUV'),('114','Napoli','NAP'),('104','AS Roma','ROM'),('112','Lazio','LAZ'),('105','Atalanta','ATA'),('109','Fiorentina','FIO'),('107','Bologna','BOL'),('239','Torino','TOR'),
      ('118','Udinese','UDI'),('3263','Genoa','GEN'),('2925','Cagliari','CAG'),('119','Hellas Verona','VER'),('3997','Sassuolo','SAS'),('115','Parma','PAR'),('113','Lecce','LEC'),('2572','Como','COM'),('17530','Venezia','VEN'),('3998','Pisa','PIS')]
def iso(dm): return (datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=dm)).strftime('%Y-%m-%dT%H:%MZ')
def squadra(i): t=NOMI[i]; return {'id':t[0],'displayName':t[1],'shortDisplayName':t[1],'abbreviation':t[2],'logo':'https://a.espncdn.com/i/teamlogos/soccer/500/%s.png'%t[0],'logos':[{'href':'https://a.espncdn.com/i/teamlogos/soccer/500/%s.png'%t[0]}]}
def evento(eid, dm, c, f, gc=None, gf=None, stato='pre', minuto='', scoreboard=True, det=None):
    ty={'pre':{'name':'STATUS_SCHEDULED','state':'pre','completed':False,'shortDetail':'Scheduled'},'in':{'name':'STATUS_SECOND_HALF','state':'in','completed':False,'shortDetail':minuto},'post':{'name':'STATUS_FULL_TIME','state':'post','completed':True,'shortDetail':'FT'}}[stato]
    sc=lambda v: (str(v) if scoreboard else {'value':float(v),'displayValue':str(v)}) if v is not None else None
    st={'displayClock':minuto,'type':ty}
    comp={'date':iso(dm),'venue':{'fullName':'Stadio di prova','address':{'city':'Turin, Italy'}},'status':st,'details':det or [],'competitors':[{'homeAway':'home','team':squadra(c),'score':sc(gc)},{'homeAway':'away','team':squadra(f),'score':sc(gf)}]}
    return {'id':eid,'date':iso(dm),'name':'x','status':st,'competitions':[comp]}
CLASS={'children':[{'abbreviation':'2026-2027','standings':{'entries':[{'team':squadra(i),'stats':[{'name':'gamesPlayed','value':13.0},{'name':'wins','value':float(max(0,11-i//2))},{'name':'ties','value':2.0},{'name':'losses','value':float(i//2)},{'name':'pointsFor','value':float(30-i)},{'name':'pointsAgainst','value':float(10+i)},{'name':'points','value':float(40-2*i)},{'name':'rank','value':float(i+1)}]} for i in range(20)]}}]}
GOL=[{'type':{'text':'Goal'},'clock':{'displayValue':"23'"},'team':{'id':'103'},'scoringPlay':True,'athletesInvolved':[{'displayName':'Attaccante Uno'}]},{'type':{'text':'Goal'},'clock':{'displayValue':"51'"},'team':{'id':'110'},'scoringPlay':True,'penaltyKick':True,'athletesInvolved':[{'displayName':'Punta Due'}]}]
PUNTI=[1,1]
def tabellone(): return {'events':[evento('9001',-60,0,1,PUNTI[0],PUNTI[1],'in',"62'",True,GOL), evento('9002',-3000,2,3,2,0,'post','',True), evento('9003',2000,4,5)]}
def calendario(tid, fixture):
    i=[n[0] for n in NOMI].index(tid)
    if fixture: return {'events':[evento('8%s1'%tid,5000,i,6,scoreboard=False), evento('8%s2'%tid,15000,7,i,scoreboard=False)]}
    return {'events':[evento('7%s%d'%(tid,k),-10000*(k+1),i if k%2 else 8+k,8+k if k%2 else i,2,k%3,'post','',False) for k in range(6)]}
def rosa(tid): 
    def g(n,nome,r,pres,gol,inf=None): return {'id':tid+str(n),'displayName':nome,'jersey':str(n),'position':{'abbreviation':r},'age':25,'citizenship':'Italy','injuries':[inf] if inf else [],'status':{'type':'active','name':'Active'},'statistics':{'splits':{'categories':[{'name':'general','stats':[{'name':'appearances','value':float(pres)},{'name':'yellowCards','value':1.0}]},{'name':'offensive','stats':[{'name':'totalGoals','value':float(gol)},{'name':'goalAssists','value':2.0}]}]}}}
    return {'athletes':[g(1,'Portiere Primo','G',13,0),g(4,'Difensore Rotto','D',6,0,{'status':'Out','type':{'description':'injury'},'date':'2026-12-01T00:00Z'}),g(8,'Mediano Buono','M',12,2),g(9,'Attaccante Uno','F',13,9),g(11,'<img src=x onerror=window._x=1>','F',3,1)]}
FORM={'rosters':[{'homeAway':'home','team':{'id':'103'},'formation':'4-3-3','roster':[{'starter':True,'jersey':'1','athlete':{'displayName':'Portiere Primo'},'position':{'abbreviation':'G'}},{'starter':True,'jersey':'9','athlete':{'displayName':'Attaccante Uno'},'position':{'abbreviation':'F'},'subbedOut':True},{'starter':False,'jersey':'19','athlete':{'displayName':'Riserva Entrata'},'subbedIn':True}]},{'homeAway':'away','team':{'id':'110'},'formation':'3-5-2','roster':[{'starter':True,'jersey':'10','athlete':{'displayName':'Punta Due'}}]}]}
import base64
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')
CH=[]; GIU=[False]; SENZA=[False]
async def espn(route):
    u=route.request.url
    if 'espncdn' in u: return await route.fulfill(status=200,content_type='image/png',body=PNG)
    CH.append(u.split('/apis')[1][:70])
    if GIU[0]: return await route.abort()
    if '/standings' in u: return await route.fulfill(json=CLASS, headers={'access-control-allow-origin':'*'})
    if '/scoreboard' in u and 'dates=' in u and SENZA[0]: return await route.fulfill(status=400, json={}, headers={'access-control-allow-origin':'*'})
    if '/scoreboard' in u: return await route.fulfill(json=tabellone(), headers={'access-control-allow-origin':'*'})
    m=re.search(r'/teams/(\d+)/(schedule|roster)',u)
    if m and m.group(2)=='schedule': return await route.fulfill(json=calendario(m.group(1),'fixture=true' in u), headers={'access-control-allow-origin':'*'})
    if m: return await route.fulfill(json=rosa(m.group(1)), headers={'access-control-allow-origin':'*'})
    if '/summary' in u: return await route.fulfill(json=FORM, headers={'access-control-allow-origin':'*'})
    await route.fulfill(status=404,json={})
async def apri_calcio(E):
    await E.evaluate("document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"); await E.evaluate("apri('mio')"); await E.wait_for_timeout(900)
    if await E.locator('[data-sezmod=calcio]').count(): await E.click('[data-sezmod=calcio]'); await E.wait_for_timeout(1200)
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'d'); await E._c.route(re.compile(r'https://(site\.api\.espn\.com|a\.espncdn\.com)/.*'), espn); await E.set_viewport_size({'width':393,'height':852})
        await apri_calcio(E)
        TABS="[...document.querySelectorAll('.ca-tabs button')].map(b=>b.innerText.trim()).join('|')"
        await E.wait_for_timeout(1500); t=await E.inner_text('#main'); atteso('La tua squadra del cuore' in t and await E.locator('.ca-venti [data-tifo]').count()==20 and 'Per quale squadra' not in t, 'd: la prima volta sceglie la squadra del cuore tra le venti')
        atteso(await E.evaluate("!!document.querySelector('#caCampo svg') && document.documentElement.classList.contains('ca-campo') && getComputedStyle(document.getElementById('caCampo')).position==='fixed'"), 'dietro la pagina c\'è il campo visto dall\'alto')
        pr=await E.evaluate(CHK); atteso(not pr, f'impaginazione della scelta: {pr}')
        await E.click('[data-tifo="110"]'); await E.wait_for_timeout(2200)
        tabs=await E.evaluate(TABS); atteso(tabs=='Inter|🏆 Serie A', 'scelta l\'Inter: la sua pagina e la Serie A: '+tabs)
        nota=await E.inner_text('.ca-nota'); atteso('Tifi Inter' in nota and 'Cambia squadra' in nota and 'Segui un\'altra' in nota, 'in fondo: per chi tifi, cambia squadra, segui un\'altra')
        # se ne può seguire un'altra: resta accanto alla squadra del cuore
        await E.click('[data-a=altra]'); await E.wait_for_timeout(500); atteso(await E.locator('.ca-venti [data-tifo]').count()==19 and await E.locator('.ca-venti [data-tifo="110"]').count()==0, 'segui un\'altra: le altre diciannove')
        await E.click('[data-a=annulla]'); await E.wait_for_timeout(400); atteso(await E.evaluate(TABS)=='Inter|🏆 Serie A', '«Lascia com\'è» non cambia niente')
        await E.click('[data-a=altra]'); await E.wait_for_timeout(500); await E.click('[data-tifo="103"]'); await E.wait_for_timeout(2200)
        atteso('Milan' in await E.inner_text('.ca-tabs .on'), 'la squadra appena aggiunta si apre subito')
        await E.click('.ca-tabs [data-pag="0"]'); await E.wait_for_timeout(700)
        tabs=await E.evaluate(TABS); print('linguette:', tabs)
        atteso(tabs=='Inter|Milan|🏆 Serie A', 'd: la squadra del cuore per prima, l\'altra accanto, poi la Serie A: '+tabs)
        p0=await E.evaluate("document.querySelectorAll('.ca-pag .calpg')[0].innerText"); p0=p0.replace('IN CORSO','In corso').replace('NON DISPONIBILI','Non disponibili').replace('MARCATORI','Marcatori'); print('pagina Inter:', p0[:260].replace('\n',' | '))
        atteso('2ª in classifica' in p0 and '38 punti' in p0 and 'In corso' in p0 and "62'" in p0 and '1–1' in p0 and 'Punta Due' in p0 and '(rig.)' in p0, 'pagina della squadra: posizione, punti, partita in corso con marcatori')
        atteso('Ultime partite' in p0 and 'Prossime partite' in p0 and 'Classifica' in p0 and 'Non disponibili (1)' in p0 and 'Difensore Rotto' in p0 and 'Marcatori' in p0, 'ultime, prossime, classifica, infortunati e marcatori')
        atteso(not await E.evaluate("!!window._x || !!document.querySelector('.ca img[src=x]')"), 'un nome scritto male nei dati resta testo')
        if await E.locator('.ca-forma[data-a=legenda]').count():
            await E.locator('.ca-forma[data-a=legenda]').first.click(); await E.wait_for_timeout(400); lg=await E.evaluate("(document.querySelector('.ca-leg')||{}).innerText||''"); atteso('vinta' in lg and 'pareggiata' in lg and 'persa' in lg and 'più recente' in lg and not await E.evaluate(CHK), 'toccando V N P si apre la legenda (vinta, pareggiata, persa): '+lg.replace('\n',' '))
            await E.screenshot(path=os.path.join(TMP,'calcio_legenda.png')); await E.locator('.ca-forma[data-a=legenda]').first.click(); await E.wait_for_timeout(400); atteso(await E.locator('.ca-leg').count()==0, 'toccando di nuovo la legenda si chiude')
        else: atteso(False, 'nella testa della squadra ci sono le ultime partite V N P')
        await E.click('[data-rosa="110"]'); await E.wait_for_timeout(400); t=(await E.inner_text('#main')).upper(); atteso('PORTIERI' in t and 'ATTACCANTI' in t and 'CENTROCAMPISTI' in t, 'tutta la rosa per ruolo')
        await E.locator('.ca-pag .calpg').nth(0).locator('[data-partita="9001"]').first.click(); await E.wait_for_timeout(1200)
        f=await E.evaluate("(document.querySelector('[data-formaz]')||{}).innerText||''"); print('formazioni:', f.replace('\n',' | ')[:160]); atteso('4-3-3' in f and 'Portiere Primo' in f and 'Riserva Entrata' in f, 'toccando la partita: le formazioni e chi è entrato')
        await E.click('.ca-tabs [data-pag="2"]'); await E.wait_for_timeout(900)
        s=await E.evaluate("JSON.stringify([document.querySelectorAll('.ca-pag .calpg')[2].querySelectorAll('tbody tr').length, document.querySelectorAll('.ca-pag .calpg')[2].querySelectorAll('tr.mia').length, document.querySelector('.ca-tabs .on').innerText.trim()])"); print('Serie A:', s)
        atteso(s=='[20,2,"🏆 Serie A"]', 'pagina Serie A: 20 squadre, le due seguite evidenziate')
        for W,H in [(393,852),(375,667),(320,568)]:
            await E.set_viewport_size({'width':W,'height':H}); await E.wait_for_timeout(500)
            for i in range(3):
                await E.click(f'.ca-tabs [data-pag="{i}"]'); await E.wait_for_timeout(600); pr=await E.evaluate(CHK); atteso(not pr, f'impaginazione a {W} px, pagina {i}: {pr}')
            if W==393: await E.click('.ca-tabs [data-pag="0"]'); await E.wait_for_timeout(600); await E.screenshot(path=os.path.join(TMP,'calcio_1.png'), full_page=True)
        await E.set_viewport_size({'width':393,'height':852}); await E.click('.ca-tabs [data-pag="0"]'); await E.wait_for_timeout(500)
        # aggiorna a richiesta: tasto e trascinando verso il basso
        n=len(CH); await E.click('[data-a=aggiorna]'); await E.wait_for_timeout(1500); atteso(len(CH)>=n+6, 'il tasto «Aggiorna» rilegge classifica, giornata e calendari (%d richieste)'%(len(CH)-n))
        n=len(CH); await tira(E); await E.wait_for_timeout(1500); atteso(len(CH)>=n+6, 'trascinando verso il basso si aggiorna (%d richieste)'%(len(CH)-n))
        # senza rete: resta l'ultima copia e lo dice
        GIU[0]=True; await E.click('[data-a=aggiorna]'); await E.wait_for_timeout(1500); t=await E.inner_text('#main'); atteso('non riuscito' in t and '2ª in classifica' in t, 'senza risposta: avvisa e tiene i dati di prima'); GIU[0]=False
        # all'apertura dell'app si aggiorna da solo (c'è una partita in corso: dopo un minuto), senza aprire la pagina
        await E.evaluate("(()=>{const m=JSON.parse(localStorage.getItem('fm-calcio-v1'));m.t.tutto=Date.now()-2*60000;localStorage.setItem('fm-calcio-v1',JSON.stringify(m))})()")
        n=len(CH); await E.evaluate("apri('casa')"); await E.reload(); await E.wait_for_timeout(3800)
        atteso(len(CH)>=n+6 and await E.evaluate("pagina")=='casa', 'aprendo l\'app i risultati si aggiornano da soli (%d richieste)'%(len(CH)-n))
        o=await E.inner_text('#main'); print('in Oggi:', [r for r in o.split('\n') if 'MIL' in r or 'INT' in r][:2]); atteso('MIL 1–1 INT' in o, 'in Oggi la partita in corso della propria squadra')
        # (12/12/2026) Oggi adesso chiede da solo gli orari GTT («I miei mezzi», fermate vicine): le paline finiscono nello stesso elenco CH (base.py), qui si contano solo le richieste del calcio
        nc=lambda: sum(1 for x in CH if not str(x).isdigit())
        n=nc(); await E.reload(); await E.wait_for_timeout(3500); atteso(nc()==n, 'riaprendo subito non richiede di nuovo (una volta al minuto se si gioca)')
        # il servizio rifiuta l'intervallo di giorni: si ripiega sulle partite del giorno, senza errori, e per un giorno non si riprova
        SENZA[0]=True; await apri_calcio(E); n=len(CH); await E.click('[data-a=aggiorna]'); await E.wait_for_timeout(1800); t=await E.inner_text('#main')
        atteso('non riuscito' not in t and sum('scoreboard' in x for x in CH[n:])==2 and "62'" in t, 'intervallo rifiutato: partite del giorno, nessun errore')
        n=len(CH); await E.click('[data-a=aggiorna]'); await E.wait_for_timeout(1800); atteso(sum('scoreboard' in x for x in CH[n:])==1, 'e non si riprova subito con l\'intervallo'); SENZA[0]=False
        # i tasti animati in cima alla pagina portano i dati veri e fanno quello che dicono
        await apri_calcio(E); await E.click('.ca-tabs [data-pag="0"]'); await E.wait_for_timeout(900)
        TT="[...document.querySelectorAll('#fmDis [data-vai]')].map(g=>g.getAttribute('aria-label')+'→'+g.dataset.vai+'→'+Math.round(g.getBoundingClientRect().width))"
        tt=await E.evaluate(TT); print('tasti:', tt)
        atteso(len(tt)==4 and 'MIL 1–1 INT' in tt[0] and 'in corso' in tt[0] and '2ª · 38 punti' in tt[1] and '1 non disponibile' in tt[2] and 'alle ' in tt[3] and all(int(x.split('→')[2])>=44 for x in tt), 'Calcio: quattro tasti con partita in corso, posizione, indisponibili e ora dell\'aggiornamento')
        atteso(await E.evaluate("!!document.querySelector('#fmDis circle[fill=\"#e03131\"]')"), 'sul tasto della partita in corso c\'è il segno rosso')
        # i suoni: all'apertura il fischio del calcio d'inizio; se la squadra del cuore (qui l'Inter, in trasferta) segna mentre l'app è aperta, fischio e striscia «GOL»
        GOLN="FM.suoni.registro().filter(x=>x==='gol').length"
        atteso('calcio' in await E.evaluate("FM.suoni.registro()"), 'aprendo il Calcio parte il suono del calcio d\'inizio')
        r0=await E.evaluate(GOLN); PUNTI[1]=2; await E.evaluate("FM.moduli.calcio.aggiorna(true)"); await E.wait_for_timeout(1500)
        g=await E.evaluate("["+GOLN+", (document.querySelector('.ca-gol')||{}).innerText||'']"); atteso(g[0]==r0+1 and 'GOL INTER' in g[1] and '1–2' in g[1], 'gol della squadra del cuore: fischio e striscia «GOL»: '+str(g))
        PUNTI[0]=2; await E.evaluate("FM.moduli.calcio.aggiorna(true)"); await E.wait_for_timeout(1500); atteso(await E.evaluate(GOLN)==r0+1, 'se segna l\'altra squadra niente fischio')
        PUNTI[0]=1; PUNTI[1]=1; await E.evaluate("FM.moduli.calcio.aggiorna(true)"); await E.wait_for_timeout(1500); atteso(await E.evaluate(GOLN)==r0+1, 'un risultato corretto all\'indietro non fa fischiare')
        TOC="(a)=>document.querySelector('#fmDis [data-vai=\"az:calcio:'+a+'\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))"
        await E.evaluate(TOC,'classifica'); await E.wait_for_timeout(1200); atteso('Serie A' in await E.inner_text('.ca-tabs .on'), 'tasto «classifica»: apre la pagina della Serie A')
        await E.evaluate(TOC,'giocatori'); await E.wait_for_timeout(1500); atteso('Inter' in await E.inner_text('.ca-tabs .on') and 'PORTIERI' in (await E.inner_text('.ca-pag')).upper(), 'tasto «giocatori»: torna alla squadra e apre tutta la rosa')
        n=len(CH); await E.evaluate(TOC,'aggiorna'); await E.wait_for_timeout(1500); atteso(len(CH)>=n+6, 'tasto «aggiorna»: rilegge i dati (%d richieste)'%(len(CH)-n))
        await E.click('.ca-tabs [data-pag="1"]'); await E.wait_for_timeout(1200); tt=await E.evaluate(TT); atteso('1ª · 40 punti' in tt[1], 'cambiando squadra i tasti portano i dati dell\'altra: '+tt[1])
        await E.evaluate("window.scrollTo(0,0)"); await E.click('.ca-tabs [data-pag="0"]'); await E.wait_for_timeout(600)
        # si trova subito: tasto nella barra in basso, voce nel menu e riquadro in Oggi
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(700); await E.evaluate("document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())")
        atteso(await E.locator('#nav [data-m="mio:calcio"]').count()==1 and await E.locator('#main [data-go="mod:mio:calcio"]').count()==1, 'Calcio nella barra in basso e in un riquadro di Oggi')
        await E.click('#nav [data-m="mio:calcio"]'); await E.wait_for_timeout(1200)
        atteso(await E.inner_text('#titolo')=='Calcio' and await E.locator('.ca-tabs').count()==1 and 'Calcio' in await E.inner_text('#nav .on'), 'dalla barra in basso si apre il Calcio, e il tasto resta acceso')
        atteso(not await E.evaluate(CHK), 'impaginazione con cinque tasti nella barra')
        await E.click('#menuBtn'); await E.wait_for_timeout(300); mn=(await E.inner_text('#menuV')).replace('\n',' '); await E.click('#menu .velo',position={'x':20,'y':300})
        atteso('⚽ Calcio' in mn and 'Moduli' not in mn and 'Condivisi' not in mn, 'menu: c\'è Calcio, non ci sono Moduli e Condivisi: '+mn)
        # dove si gioca e dove vederla (11/12/2026): stadio con la città, DAZN sempre, Sky e NOW nelle tre fasce (ora italiana), «In chiaro?» con la spiegazione e i siti ufficiali
        TV="(q)=>{const t=FM.moduli.calcio.prova.tv(q);return t?t.sky:null}"
        fasce=[await E.evaluate(TV,q) for q in ['2026-12-12T19:45Z','2026-12-13T17:00Z','2026-12-14T19:45Z','2026-09-20T16:00Z','2026-12-13T14:00Z','2026-12-13T19:45Z','2026-12-14T17:30Z','2029-08-25T18:45Z','boh']]
        atteso(fasce==[True,True,True,True,False,False,False,None,None], 'Sky e NOW: sabato 20:45, domenica 18, lunedì 20:45 in ora italiana (anche con l\'ora legale); le altre solo DAZN; dopo giugno 2029 niente: '+str(fasce))
        atteso(await E.evaluate("FM.moduli.calcio.prova.cittaIt('Turin, Italy')+'|'+FM.moduli.calcio.prova.cittaIt('Bergamo')+'|'+FM.moduli.calcio.prova.cittaIt(null)")=='Torino|Bergamo|', 'la città dello stadio in italiano')
        await apri_calcio(E); await E.wait_for_timeout(1200)
        gr=await E.evaluate("[...document.querySelectorAll('.calpg')[0].querySelectorAll('.ca-big')].map(c=>c.innerText.replace(/\\s+/g,' ')).join(' ## ')"); print('schede grandi:', gr[:260])
        atteso('🏟️ Stadio di prova, Torino' in gr and '📺 DAZN' in gr and 'In chiaro?' in gr, 'nella scheda della partita: stadio con la città e dove vederla')
        atteso(await E.evaluate("[...document.querySelectorAll('.calpg')[0].querySelectorAll('.ca-big')].filter(c=>/Ultima partita/.test(c.innerText)).every(c=>!c.querySelector('.ca-tv')&&/Stadio di prova/.test(c.innerText))"), 'la partita già giocata dice lo stadio ma non dove vederla')
        await E.evaluate("document.querySelector('.calpg .ca-chiaro summary').click()"); await E.wait_for_timeout(300); ch=(await E.evaluate("document.querySelector('.calpg .ca-chiaro').textContent")).replace('\n',' '); lk=await E.evaluate("[...document.querySelector('.calpg .ca-chiaro').querySelectorAll('a')].map(a=>a.href+a.target+a.rel).join()"); print('in chiaro:', await E.evaluate("document.querySelector('.calpg .ca-chiaro').open"), ch[:120], '|', lk)
        atteso(all(x in ch for x in ['Tutte le partite sono su DAZN','Sky e NOW ne trasmettono tre a giornata','fino a cinque a stagione','Rai e Mediaset','Lega Serie A','DAZN ↗']) and lk=='https://www.legaseriea.it/_blanknoopener,https://www.dazn.com/_blanknoopener', '«In chiaro?»: la regola, le cinque gratis di DAZN, le sintesi e i due siti ufficiali')
        atteso('📺 DAZN' in await E.evaluate("[...document.querySelectorAll('.calpg')[0].querySelectorAll('.ca-p .q')].map(x=>x.innerText).join(' | ')"), 'anche nelle prossime partite c\'è dove vederle')
        for W,H in [(393,852),(320,568)]:
            await E.set_viewport_size({'width':W,'height':H}); await E.wait_for_timeout(350); pr=await E.evaluate(CHK); atteso(not pr, f'con stadio e tv a {W} px: {pr}')
        await E.set_viewport_size({'width':393,'height':852}); await E.screenshot(path=os.path.join(TMP,'calcio_tv.png'))
        # fuori dal Calcio il campo sparisce
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(600); atteso(not await E.evaluate("!!document.getElementById('caCampo') || document.documentElement.classList.contains('ca-campo')"), 'uscendo dal Calcio il campo dietro la pagina sparisce')
        # e: come tutti, comincia scegliendo; poi può cambiare squadra del cuore e smettere di seguirne una
        F,eF=await entra(b,R,'e'); await F._c.route(re.compile(r'https://(site\.api\.espn\.com|a\.espncdn\.com)/.*'), espn); await F.set_viewport_size({'width':393,'height':852}); await apri_calcio(F); await F.wait_for_timeout(1800)
        atteso('La tua squadra del cuore' in await F.inner_text('#main') and await F.locator('.ca-venti [data-tifo]').count()==20, 'e: anche qui si parte dalla scelta della squadra del cuore')
        for W in (393,320):
            await F.set_viewport_size({'width':W,'height':852 if W==393 else 568}); await F.wait_for_timeout(400); pr=await F.evaluate(CHK); atteso(not pr, f'e: impaginazione della scelta a {W} px: {pr}')
        await F.set_viewport_size({'width':393,'height':852}); await F.screenshot(path=os.path.join(TMP,'calcio_scelta.png'))
        await F.click('[data-tifo="111"]'); await F.wait_for_timeout(2200); tabs=await F.evaluate(TABS); atteso(tabs=='Juventus|🏆 Serie A', 'e: scelta la Juventus: '+tabs)
        await F.click('[data-a=altra]'); await F.wait_for_timeout(400); await F.click('[data-tifo="239"]'); await F.wait_for_timeout(1800); atteso(await F.evaluate(TABS)=='Juventus|Torino|🏆 Serie A', 'e: segue anche il Torino')
        await F.click('[data-a=cuore]'); await F.wait_for_timeout(400); atteso('Adesso tifi Juventus' in await F.inner_text('.ca-sc') and await F.locator('.ca-venti [data-tifo]').count()==20, '«Cambia squadra»: dice per chi tifi e mostra le venti')
        await F.click('[data-tifo="114"]'); await F.wait_for_timeout(1800); tabs=await F.evaluate(TABS); atteso(tabs=='Napoli|Torino|🏆 Serie A' and 'Tifi Napoli' in await F.inner_text('.ca-nota'), 'cambiata la squadra del cuore, l\'altra seguita resta: '+tabs)
        await F.click('[data-togli="239"]'); await F.wait_for_timeout(900); atteso(await F.evaluate(TABS)=='Napoli|🏆 Serie A', 'tolta la squadra seguita')
        await F.reload(); await F.wait_for_timeout(2500); await apri_calcio(F); await F.wait_for_timeout(1200); atteso(await F.evaluate(TABS)=='Napoli|🏆 Serie A', 'riaprendo l\'app la scelta è rimasta')
        atteso(not await F.evaluate(CHK), 'e: impaginazione'); await F.screenshot(path=os.path.join(TMP,'calcio_e.png'))
        print('errori',eR,eE,eF); await b.close()
asyncio.run(main())
