import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio, re, sys, time, json
"""Gli avvisi GTT dal feed ufficiale. Prima parte (senza browser): sorgenti/avvisi/feed.py legge un feed protobuf costruito qui e lo converte
(sciopero = tutte le linee, codici di linea → nomi, scaduti tolti, linee extraurbane tolte, linee lette dal titolo). Seconda parte: le app leggono
muoviti/avvisi-gtt.json dal proprio sito e non chiedono altro; se il file è vecchio, rotto o manca tornano al metodo di riserva."""
sys.path.insert(0, os.path.join(QUI, '..', 'avvisi')); import feed
# ---- un piccolo scrittore protobuf, solo per costruire il feed di prova
def vi(n):
    o=b''
    while True:
        x=n&127; n>>=7
        if n: o+=bytes([x|128])
        else: return o+bytes([x])
def f_v(num,v): return vi(num<<3)+vi(v)
def f_b(num,b): return vi(num<<3|2)+vi(len(b))+b
def tr(t): return f_b(1, f_b(1,t.encode())+f_b(2,b'it'))
def avviso(titolo, linee=(), agenzie=(), fermate=(), da=0, a=0, causa=2, effetto=4, url='https://www.gtt.to.it/cms/avvisi-e-informazioni-di-servizio/torino-e-cintura/1-x'):
    al=f_b(1, f_v(1,da)+f_v(2,a)) if da or a else b''
    for l in linee: al+=f_b(5, f_b(2,l.encode()))
    for g in agenzie: al+=f_b(5, f_b(1,g.encode()))
    for s in fermate: al+=f_b(5, f_b(5,s.encode()))
    al+=f_v(6,causa)+f_v(7,effetto)+f_b(8,tr(url))+f_b(10,tr(titolo))+f_b(11,tr('descrizione'))
    return f_b(2, f_b(1,b'id')+f_b(5,al))
ORA=int(time.time()); GG=86400
FEED=f_b(1, f_b(1,b'2.0')+f_v(3,ORA))+b''.join([
    avviso('Linea 10 deviata in via Po', ['10U'], fermate=['127','128'], da=ORA-GG, a=ORA+GG),
    avviso('Linea 79/ limitata', ['79BU'], da=ORA-GG, a=ORA+GG, url='http://www.gtt.to.it/cms/percorari/urbano'),
    avviso('Sciopero di 24 ore', agenzie=['U','E'], da=ORA+GG, a=ORA+2*GG, causa=3),
    avviso('Avviso già finito', ['10U'], da=ORA-3*GG, a=ORA-GG),
    avviso('Linea 3107 extraurbana deviata', ['3107E'], da=ORA-GG, a=ORA+GG),
    avviso('Intensificazione linee 4,10 e 17B.', agenzie=['U'], da=ORA-GG, a=ORA+GG),
    avviso('Corteo in centro', agenzie=['U'], da=ORA-GG, a=ORA+GG),
    avviso('Fermata n. 3244 sospesa', fermate=['900'], da=ORA-GG, a=ORA+GG),
    avviso('Linea 10 deviata in via Po', ['10U'], fermate=['127','128'], da=ORA-GG, a=ORA+GG),
    avviso('Linea sconosciuta', ['ZZZU'], da=ORA-GG, a=ORA+GG),
    avviso('Metro: ascensore fermo', ['METROU'], da=ORA-GG, a=0, url='https://esempio.it/x')])
COD={'10U':'10','4U':'4','17BU':'17/','79BU':'79/','3107E':'3107','METROU':'M1'}; URB={'10','4','17/','79/','M1'}
def parte_python():
    ts,gr=feed.leggi(FEED); atteso(ts==ORA and len(gr)==11, f'il feed si legge: ora e 11 avvisi ({ts==ORA}, {len(gr)})')
    atteso(gr[0]['linee']==['10U'] and gr[0]['fermate']==2 and gr[0]['periodi']==[(ORA-GG,ORA+GG)] and gr[2]['causa']==3 and gr[2]['agenzie']==['U','E'], 'di ogni avviso: linee, fermate, periodo, causa: '+str(gr[0])[:120])
    L=feed.converti(gr,COD,ORA,URB); T={a['titolo']:a for a in L}
    atteso(L[0]['quando']=='sciopero' and L[0]['linee']==['*'], 'lo sciopero vale per tutte le linee e sta in cima: '+str(L[0])[:100])
    atteso(T['Linea 79/ limitata']['linee']==['79/'] and T['Linea 79/ limitata']['url'].startswith('https://www.gtt.to.it/'), 'il codice 79BU diventa «79/» e l\'indirizzo http diventa https: '+str(T['Linea 79/ limitata']))
    atteso('Avviso già finito' not in T and 'Linea 3107 extraurbana deviata' not in T and 'Corteo in centro' not in T and 'Fermata n. 3244 sospesa' not in T and 'Linea sconosciuta' not in T, 'tolti: scaduto, extraurbano, generico senza linee, fermata sola, linea sconosciuta: '+str(sorted(T)))
    atteso(T['Intensificazione linee 4,10 e 17B.']['linee']==['4','10','17/'], 'senza codici le linee si leggono dal titolo (17B → 17/): '+str(T['Intensificazione linee 4,10 e 17B.']['linee']))
    atteso(sum(1 for a in L if a['titolo']=='Linea 10 deviata in via Po')==1, 'due avvisi uguali ne fanno uno')
    m=T['Metro: ascensore fermo']; atteso(m['linee']==['M1'] and m['a'] is None and m['da'] is None and m['url']==feed.PAGINA and re.match(r'\d{4}-\d\d-\d\dT\d\d:\d\d$',T['Linea 79/ limitata']['da'] or ''), 'senza fine resta aperto; un indirizzo non di GTT diventa la pagina degli avvisi: '+str(m))
    try: list(feed.campi(FEED[:-3])); rotto=False
    except Exception: rotto=True
    atteso(rotto, 'un feed troncato viene rifiutato, non letto a metà')
    return L
def file_feed(L, eta_ore=0): return json.dumps({'agg':'x','iso':'x','ts':int((time.time()-eta_ore*3600)*1000),'fonte':feed.PAGINA,'via':'feed','linee':L})
STATO={'corpo':None,'stato':200}; RICH=[]
async def rotta_feed(route): RICH.append('feed:'+re.sub(r'^https?://[^/]+','',route.request.url)); await route.fulfill(status=STATO['stato'], body=STATO['corpo'] or '', content_type='application/json')
async def rotte(route):
    u=route.request.url
    if 'avvisi-e-informazioni-di-servizio' in u or 'r.jina.ai' in u: RICH.append('riserva'); return await route.abort()
    return await gtt3(route)
async def prepara(p):
    await p._c.unroute(SENZA_FEED); await p._c.route(SENZA_FEED, rotta_feed)
    await p._c.unroute(re.compile(r'https://(www\.gtt|gpa\.madbob|api\.open-meteo).*')); await p._c.route(re.compile(r'https://(www\.gtt|gpa\.madbob|api\.open-meteo|r\.jina\.ai).*'),rotte)
async def main():
    global ctx
    ctx=ctx3
    L=parte_python()
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); p,errs=await ctx3(b); await prepara(p)
        STATO['corpo']=file_feed(L); await p.goto('http://localhost:8766/muoviti/'); await p.wait_for_timeout(2500)
        d=await p.evaluate("FM_AVVISI.dati()"); att=await p.evaluate("FM_AVVISI.attivi()")
        atteso(d.get('via')=='feed' and 'riserva' not in RICH and any(r.endswith('/muoviti/avvisi-gtt.json') for r in RICH), f'Muoviti legge gli avvisi dal file del sito e non chiede altro: via {d.get("via")}, richieste {RICH}')
        atteso(len(att)==len(L) and att[0]['linee']==['*'] and att[0]['quando']=='sciopero' and any(a['linee']==['79/'] for a in att), f'gli avvisi del file arrivano tutti, sciopero compreso: {len(att)} su {len(L)}')
        atteso(await p.evaluate("FM_AVVISI.stato().oggi") and not await p.evaluate("FM_AVVISI.stato().fallito"), 'il controllo del giorno risulta fatto')
        # file fermo da 13 ore: non ci si fida, si passa al metodo di riserva (che qui non risponde → tentativo fallito, restano gli avvisi di prima)
        RICH.clear(); STATO['corpo']=file_feed(L[:1],13); await p.evaluate("(()=>{const v=JSON.parse(localStorage.getItem('fm-avvisi-gtt'));v.ts-=864e5;localStorage.setItem('fm-avvisi-gtt',JSON.stringify(v))})()")
        await p.evaluate("FM_AVVISI.aggiorna(true)"); await p.wait_for_timeout(600); s=await p.evaluate("FM_AVVISI.stato()")
        atteso('riserva' in RICH and s['fallito'] and len(await p.evaluate("FM_AVVISI.dati().linee"))==len(L), f'file fermo da 13 ore: si prova la riserva e restano gli avvisi di prima: {RICH} {s}')
        # file rotto e file mancante: stessa cosa, nessun errore
        for nome,corpo,stato in (('rotto','{"linee":',200),('senza elenco','{"ts":%d}'%(time.time()*1000),200),('mancante','',404)):
            RICH.clear(); STATO['corpo']=corpo; STATO['stato']=stato; await p.evaluate("(()=>{const v=JSON.parse(localStorage.getItem('fm-avvisi-gtt'));delete v.prova;localStorage.setItem('fm-avvisi-gtt',JSON.stringify(v))})()")
            await p.evaluate("FM_AVVISI.aggiorna(true)"); await p.wait_for_timeout(500)
            atteso('riserva' in RICH and len(await p.evaluate("FM_AVVISI.dati().linee"))==len(L), f'file {nome}: si prova la riserva, gli avvisi di prima restano: {RICH}')
        # il file torna buono: al tocco successivo (dopo l'attesa) gli avvisi si aggiornano
        RICH.clear(); STATO['corpo']=file_feed(L[:2]); STATO['stato']=200; await p.evaluate("(()=>{const v=JSON.parse(localStorage.getItem('fm-avvisi-gtt'));delete v.prova;localStorage.setItem('fm-avvisi-gtt',JSON.stringify(v))})()")
        await p.evaluate("FM_AVVISI.aggiorna(true)"); await p.wait_for_timeout(500)
        atteso(len(await p.evaluate("FM_AVVISI.dati().linee"))==2 and 'riserva' not in RICH, f'quando il file torna buono gli avvisi si aggiornano da lì: {RICH}')
        RICH.clear(); await p.evaluate("FM_AVVISI.aggiorna(true)"); await p.wait_for_timeout(300); atteso(RICH==[], f'un secondo tocco subito dopo non richiede niente: {RICH}')
        atteso(errs==[], f'nessun errore in Muoviti: {errs}')
        # app personale (linea 10): il file si chiede due cartelle più su e l'avviso compare nella pagina della linea
        R=p; await R.evaluate("document.querySelectorAll('#pop,#popA').forEach(x=>x.hidden=true)"); await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        STATO['corpo']=file_feed(L); RICH.clear(); E,eE=await entra(b,R,'e',linee=['10','60']); await prepara(type('X',(),{'_c':E.context})()); await E.evaluate("localStorage.removeItem('fm-avvisi-gtt')"); RICH.clear(); await E.reload(); await E.wait_for_timeout(3000)
        atteso(await E.evaluate("FM_AVVISI.dati().via")=='feed' and any(re.search(r'^feed:/muoviti/avvisi-gtt\.json',r) for r in RICH) and 'riserva' not in RICH, f'l\'app personale legge lo stesso file: {RICH}')
        await E.evaluate("document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove()); apri('trasporti')"); await E.wait_for_timeout(600); await E.click('.pgt button[data-p="0"]'); await E.wait_for_timeout(600)
        t=(await E.inner_text('[data-avv]')).replace('\n',' | ')
        atteso('Linea 10 deviata in via Po' in t and 'ciopero' in t and '79/' not in t, 'nella pagina della linea 10: il suo avviso e lo sciopero, non quelli delle altre linee: '+t[:200])
        atteso(eE==[], f'nessun errore nell\'app personale: {eE}')
        await b.close()
asyncio.run(main())
