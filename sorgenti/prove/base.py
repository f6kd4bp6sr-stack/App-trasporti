"""Base comune delle prove di Family e Muoviti (Playwright).
GitHub, GTT e meteo sono finti: nessuna richiesta esce dal computer, nessun dato vero.
Uso: sorgenti/prove/tutte.sh (avvia il server locale e lancia tutte le prove)."""
import sys, os, tempfile
QUI = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(tempfile.gettempdir(), "prove-family"); os.makedirs(TMP, exist_ok=True)
FALLITI = []
def atteso(ok, cosa):
    """Controllo esplicito: se non vale, la prova è fallita (tutte.sh cerca la parola FALLITO)."""
    if not ok: FALLITI.append(cosa); print("FALLITO:", cosa)
import asyncio, json, re, datetime, hashlib
from playwright.async_api import async_playwright
# (23/12/2026) i mezzi in movimento sulla mappa arrivano da soli da «Muoversi a Torino» (mezzi.js): nelle prove quel collegamento non deve mai
# uscire dal computer. Ogni contesto nasce quindi con un server finto che apre e tace; la prova che vuole un server che risponde lo mette sulla
# sua pagina (mezzi_mappa_t, mappa_prima_t): quello della pagina viene prima di questo.
from playwright.async_api import Browser as _Browser
MEZZI_FINTI = re.compile(r'mapi\.5t')
if not getattr(_Browser, '_senza_mezzi', False):
    _contesto_vero, _pagina_vera = _Browser.new_context, _Browser.new_page
    # «Si parte»: il riquadro che l'app di Marco apre da sola da un quarto d'ora prima a un quarto d'ora dopo l'ora di uscita,
    # nei giorni di lavoro scelti). Una prova cominciata poco prima di quell'ora se lo trovava davanti a metà strada, la prima volta
    # che l'app «tornava in primo piano»: pagina coperta, tocchi a vuoto (successo a mezzi_mappa_t il 23/12/2026). Nelle prove il
    # riquadro risulta quindi già visto per oggi: non si apre più da solo, e chi lo vuole provare lo apre col suo tasto. Lo stesso per la nota «Controlla i tuoi orari». Dal 27/12/2026 Muoviti non ha più né l'uno né
    # l'altra: resta per le versioni di prima, che passaggio_versione_t apre ancora.
    NIENTE_SI_PARTE = "try{if(/\\/muoviti\\//.test(location.pathname)){const k=new Date().toDateString();localStorage.setItem('mv-pop-A',k);localStorage.setItem('mv-pop-R',k);if(!localStorage.getItem('mv-orariOk'))localStorage.setItem('mv-orariOk','1')}}catch(e){}"
    # La scorta della mappa (23/12/2026): il centro e i quartieri attorno, che l'app scarica da sola una volta per ogni versione dei dati (144 file).
    # Nelle prove risulta già fatta per la versione vera dei dati: così le prove che contano le richieste della mappa misurano solo quello che si
    # guarda. La scorta si prova a parte: mappa_scorta_t (mappa finta, di un'altra versione) e mappa_t (quella vera, dopo aver tolto questo segno).
    try: _v_mappa = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'muoviti', 'mappa', 'indice.json'), encoding='utf-8'))['v']
    except Exception: _v_mappa = ''
    SCORTA_FATTA = "try{if(!localStorage.getItem('fm-mappa-scorta'))localStorage.setItem('fm-mappa-scorta'," + json.dumps(_v_mappa) + ")}catch(e){}"
    ESPN = re.compile(r'^https?://[^/]*espn')
    async def _niente_espn(route): await route.abort()
    async def _contesto(self, *a, **k):
        c = await _contesto_vero(self, *a, **k); await c.route(ESPN, _niente_espn); await c.route_web_socket(MEZZI_FINTI, lambda ws: None); await c.add_init_script(NIENTE_SI_PARTE); await c.add_init_script(SCORTA_FATTA); return c
    async def _pagina(self, *a, **k):
        p = await _pagina_vera(self, *a, **k); await p.context.route(ESPN, _niente_espn); await p.context.route_web_socket(MEZZI_FINTI, lambda ws: None); await p.context.add_init_script(NIENTE_SI_PARTE); await p.context.add_init_script(SCORTA_FATTA); return p
    _Browser.new_context, _Browser.new_page, _Browser._senza_mezzi = _contesto, _pagina, True
    # cintura e bretelle: anche un contesto nato in un altro modo non trova la strada per il server vero (il nome non si risolve)
    from playwright.async_api import BrowserType as _Tipo
    _lancio_vero = _Tipo.launch
    async def _lancio(self, *a, **k):
        k['args'] = list(k.get('args') or []) + ['--host-resolver-rules=MAP mapi.5t.torino.it ~NOTFOUND']; return await _lancio_vero(self, *a, **k)
    _Tipo.launch = _lancio
G={}; N=[0]; NOTE_G={}
# GitHub dice anche quando lo spazio è stato scritto l'ultima volta (updated_at, al secondo). Qui solo se la prova mette {}: molte hanno un orologio finto, fermo su un altro giorno
SCRITTO=None
def hhmm(d): t=datetime.datetime.now()+datetime.timedelta(minutes=d); return t.strftime('%H:%M')
def impronta(gid): return 'W/"'+hashlib.sha256(json.dumps(G[gid],sort_keys=True).encode()).hexdigest()+'"'
async def gh(route):
    req=route.request; u=req.url; m=req.method
    if u.endswith('/user'): return await route.fulfill(json={'login':'family-test'})
    gid=re.search(r'/gists(?:/([^/?]+))?',u).group(1)
    if m=='POST':
        N[0]+=1; gid='g%d'%N[0]; d=json.loads(req.post_data); G[gid]=d['files']; NOTE_G[gid]=d.get('description',''); return await route.fulfill(status=201,json={'id':gid})
    if gid is None: return await route.fulfill(json=[{'id':k,'description':NOTE_G.get(k,''),'files':{f:{} for f in v}} for k,v in G.items()]) # l'elenco dei gist dell'account
    if gid not in G: return await route.fulfill(status=404,json={})
    if m=='PATCH':
        for k,v in json.loads(req.post_data)['files'].items():
            if v is None: G[gid].pop(k,None)
            else: G[gid][k]=v
        if SCRITTO is not None: SCRITTO[gid]=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        return await route.fulfill(json={'id':gid})
    if m=='DELETE': del G[gid]; return await route.fulfill(status=204,body='')
    # come GitHub vero (dal 26/12/2026 l'app glielo chiede): ogni lettura dello spazio ha la sua impronta (ETag), leggibile dalla pagina; a chi la rimanda,
    # se niente è cambiato, un 304 senza contenuto
    H={'Content-Type':'application/json; charset=utf-8','ETag':impronta(gid),'Access-Control-Expose-Headers':'ETag'}
    if req.headers.get('if-none-match')==H['ETag']: return await route.fulfill(status=304,headers=H,body='')
    return await route.fulfill(status=200,headers=H,body=json.dumps({'id':gid,**({'updated_at':SCRITTO[gid]} if (SCRITTO or {}).get(gid) else {}),'files':{k:{'content':v['content'],'truncated':False} for k,v in G[gid].items()}}))
async def gtt(route):
    if 'gtt' in route.request.url:
        return await route.fulfill(json=[{'Linea':'10','Passaggi':';'.join(hhmm(x) for x in (4,11,19)),'PassaggiRT':[hhmm(4)]},{'Linea':'60','Passaggi':';'.join(hhmm(x) for x in (7,22)),'PassaggiRT':[]}])
    await route.abort()
# il file degli avvisi preparato dal feed GTT (muoviti/avvisi-gtt.json) nelle prove non c'è, così il risultato non dipende da quanto è
# vecchio il file vero: gli avvisi passano dal metodo di riserva. La prova avvisi_feed_t mette al suo posto un file finto.
SENZA_FEED = re.compile(r'.*/(avvisi-gtt|novita)\.json(\?.*)?$')  # lo stesso per le novità delle sezioni
async def senza_feed(route): await route.fulfill(status=404, body='')
async def ctx(b):
    c=await b.new_context(viewport={'width':390,'height':800},has_touch=True)
    await c.route('https://api.github.com/**',gh); await c.route(re.compile(r'https://(www\.gtt|gpa\.madbob|api\.open-meteo).*'),gtt)
    await c.route(SENZA_FEED, senza_feed)
    p=await c.new_page(); errs=[]; p.on('pageerror',lambda e:errs.append(str(e))); p.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
    return p,errs
CON_MESSAGGI = False # i Messaggi sono un modulo spento per tutti (23/12/2026): le prove che usano la chat mettono True, e Regia li dà a ogni app che entra
async def assegna(R, k):
    """Regia assegna a «k» i moduli che il catalogo consiglia per lui: dal 20/12/2026 niente si accende da solo."""
    if CON_MESSAGGI: await R.evaluate("k=>FM.assegnaModuli(k,['messaggi'])", k)
    await R.evaluate("""async k=>{const c=await fetch('/family/moduli/catalogo.json',{cache:'no-store'}).then(r=>r.json());FM.assegnaModuli(k,c.filter(m=>!m.nascosto&&(m.per||[]).includes(k)).map(m=>m.id))}""", k)
def paline_di(lin):
    """due fermate qualsiasi della linea (a metà di ciascuna direzione), dai dati pubblici GTT: per le prove che servono linee con le paline"""
    p = json.load(open(os.path.join(RADICE_PROVE, 'muoviti', 'fermate.json'), encoding='utf-8'))
    i = [x[0] for x in p['linee']].index(lin)
    return [d[1][len(d[1]) // 2][0] for d in p['percorsi'][str(i)][:2]]
RADICE_PROVE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
async def entra(b, R, k, guida=False, linee=None):
    """apre l'app dell'ingresso k come dopo la consegna. Le app partono senza linee (20/12/2026): linee=['4'] o
    [{'lin':'10','pal':['..','..']}] le aggiunge come farebbe la persona, per le prove che ne hanno bisogno"""
    M, e = await entra_vuota(b, R, k, guida)
    if linee:
        v = [l if isinstance(l, dict) else {'lin': l, 'pal': ['', '']} for l in linee]
        await M.evaluate("v => { FM.profilo({linee: v}); window.dispatchEvent(new Event('fm-sync')); }", v); await M.wait_for_timeout(300)
        await M.evaluate("typeof pagina !== 'undefined' && apri(pagina)"); await M.wait_for_timeout(300)
    return M, e
async def entra_vuota(b, R, k, guida=False):
    await assegna(R, k)
    M,e=await ctx(b); await M.goto(await R.evaluate(f'FM.linkInstallazione("{k}")')); await M.wait_for_timeout(500)
    await M.click('[data-a=b]'); await M.click('[data-a=ok]'); await M.wait_for_timeout(300); await M.fill('#cod', M.url); await M.click('[data-a=inc]'); await M.wait_for_timeout(1300)
    await M.wait_for_timeout(1200)
    # alla prima apertura l'app mostra «Come funziona»: le prove partono da Oggi, tranne quella che la controlla (guida=True)
    if not guida: await M.evaluate("typeof pagina !== 'undefined' && pagina === 'guida' && apri('casa')"); await M.wait_for_timeout(300)
    return M,e

# il calendario dei Turni si apre sul mese di oggi: con ‹ e › si va al mese della data, qualunque sia il giorno in cui gira la prova
AL_MESE = """k => { for (let i = 0; i < 60 && !document.querySelector(`[data-g="${k}"]`); i++) document.querySelector(`[data-a=${document.querySelector('[data-g]').dataset.g < k ? 'dopo' : 'prima'}]`).click(); }"""
def hm(k): return (datetime.datetime.now()+datetime.timedelta(minutes=k)).strftime('%H:%M')
CH=[]
async def gtt3(route):
    u=route.request.url
    if ('gtt.to.it' in u or 'madbob' in u) and re.search(r'(?:palina|stop)=',u):
        pal=re.search(r'(?:palina|stop)=(\w+)',u).group(1); CH.append(pal)
        return await route.fulfill(json=[{'Linea':'67','Direzione':'MONCALIERI, TESTONA - PIAZZA MARCONI','Passaggi':hm(24)+';'+hm(57)+';','PassaggiRT':[hm(24)]},{'Linea':'60','Direzione':'PORTA SUSA, CORSO INGHILTERRA','Passaggi':hm(26)+';','PassaggiRT':[]}])
    await route.abort()
async def ctx3(b, geo=True):
    c=await b.new_context(viewport={'width':390,'height':844},has_touch=True,**({'geolocation':{'latitude':45.0711,'longitude':7.6857},'permissions':['geolocation']} if geo else {}))
    await c.route('https://api.github.com/**',gh); await c.route(re.compile(r'https://(www\.gtt|gpa\.madbob|api\.open-meteo).*'),gtt3)
    await c.route(SENZA_FEED, senza_feed)
    p=await c.new_page(); errs=[]; p.on('pageerror',lambda e:errs.append(str(e))); p.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
    p._c=c
    return p,errs
# «Cerca» a tutta mappa (27/12/2026): le fermate stanno in un foglio sotto la mappa; un tocco sulla sua striscia lo apre (se è già aperto resta com'è)
APRI_FOGLIO="(()=>{const b=[...document.querySelectorAll('.vc-striscia [data-a=foglio]')].find(x=>x.offsetHeight);if(b&&b.getAttribute('aria-expanded')!=='true')b.click()})()"
async def tira(p):
    cdp=await p._c.new_cdp_session(p); await p.evaluate("window.scrollTo(0,0)")
    await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':200,'y':300}]})
    for y in range(300,450,10): await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':200,'y':y}]})
    await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); await p.wait_for_timeout(1200)
# controllo impaginazione: niente che esca di lato, linguette leggibili, disegno giusto in ogni pagina
CHK="""(()=>{const W=innerWidth,out=[];const vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0};
 const scr=e=>{for(let p=e.parentElement;p&&p!==document.body;p=p.parentElement){const o=getComputedStyle(p).overflowX;if(o==='auto'||o==='scroll'||o==='hidden')return p}return null};
 if(document.documentElement.scrollWidth>W+1)out.push('pagina larga '+document.documentElement.scrollWidth);
 document.querySelectorAll('main *,#fmDis,nav *,header *').forEach(e=>{if(!vis(e)||e.closest('svg'))return;let r=e.getBoundingClientRect(),lim=[0,W],x=e;
  for(let s=scr(x);s;s=scr(s)){let c=x;while(c.parentElement!==s)c=c.parentElement;const C=s.getBoundingClientRect(),cr=c.getBoundingClientRect();if(cr.left>=C.right-1||cr.right<=C.left+1)return;if(c!==e){lim=[cr.left,cr.right];break}else return}
  if(r.right>lim[1]+1.5||r.left<lim[0]-1.5)out.push((e.id||e.className&&String(e.className).slice(0,20)||e.tagName)+' '+Math.round(r.left)+'→'+Math.round(r.right)+' (spazio '+Math.round(lim[0])+'→'+Math.round(lim[1])+')')});
 document.querySelectorAll('.pgt button,nav button,.tile h3').forEach(b=>{if(vis(b)&&b.scrollWidth>b.clientWidth+1)out.push('testo tagliato: '+b.innerText.replace(/\\n/g,' '))});
 return [...new Set(out)].slice(0,8)})()"""
async def giro(E,k,W):
    await E.set_viewport_size({'width':W,'height':844 if W>380 else 667})
    res={}
    for pg in ['casa','messaggi','calendario']:
        await E.evaluate(f"apri('{pg}')"); await E.wait_for_timeout(700)
        res[pg]=(await E.evaluate("(document.querySelector('#fmDis svg')||{getAttribute:()=>'-'}).getAttribute('aria-label').slice(0,22)"), await E.evaluate(CHK))
    for s in await E.evaluate("sezioniAttive()"):
        await E.evaluate(f"apri('{s}')"); await E.wait_for_timeout(600)
        res['sez:'+s]=(await E.evaluate("(document.querySelector('#fmDis svg')||{getAttribute:()=>'-'}).getAttribute('aria-label').slice(0,22)"), await E.evaluate(CHK))
    await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(700)
    n=await E.locator('.pgt button').count()
    for i in range(n):
        await E.locator(f'.pgt button[data-p="{i}"]').click(); await E.wait_for_timeout(700)
        t=(await E.locator(f'.pgt button[data-p="{i}"]').inner_text()).replace('\n',' ')
        res['tr:'+t]=(await E.evaluate("[...document.querySelectorAll('#pager .dis')].map(d=>d.querySelector('svg')?d.dataset.dis:'').join(',').replace(/^,+|,+$/g,'')||'-'"), await E.evaluate(CHK))
    await E.evaluate("apri('imp')"); await E.wait_for_timeout(500); res['imp']=('', await E.evaluate(CHK))
    return res
